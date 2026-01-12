from typing import TypedDict, Annotated, Optional
from langgraph.graph import add_messages, StateGraph, END
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.checkpoint.memory import MemorySaver
from uuid import uuid4
from langchain_core.messages import HumanMessage, AIMessageChunk, ToolMessage
import json
import logging
import asyncio
import os
from datetime import datetime
from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from langgraph.prebuilt import ToolNode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

model = ChatOpenAI(model="gpt-4o")

# Проверка наличия API ключа Tavily
tavily_api_key = os.getenv("TAVILY_API_KEY")
if not tavily_api_key:
    logger.warning("TAVILY_API_KEY not found in environment variables. Tavily search may not work properly.")
    logger.warning("Please set TAVILY_API_KEY in your .env file. Get your key at https://tavily.com")

# Настройка Tavily для получения более полных результатов
# Временно отключаем include_answer, так как это может вызывать зависания
try:
    search_tool = TavilySearchResults(
        max_results=4,
        include_answer=False,  # Отключаем, так как может вызывать проблемы
        include_raw_content=False  # Можно включить для полного контента, но это может быть медленнее
    )
    logger.info("TavilySearchResults initialized successfully")
    if tavily_api_key:
        logger.info("Tavily API key is set")
    else:
        logger.warning("Tavily API key is NOT set - search may fail!")
except Exception as e:
    logger.error(f"Failed to initialize TavilySearchResults: {str(e)}", exc_info=True)
    raise

tools = [search_tool]

memory = MemorySaver()

llm_with_tools = model.bind_tools(tools=tools)


from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage

class State(TypedDict):
    messages: Annotated[list, add_messages]

async def agent(state: State):
    result = await llm_with_tools.ainvoke(state["messages"])
    return {
        "messages": [result],
    }

tool_node = ToolNode(tools=tools)

async def tools_router(state: State):
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and len(last_message.tool_calls) > 0:
        return "tool_node"
    else:
        return END

graph_builder = StateGraph(State)

graph_builder.add_node("model", agent)
graph_builder.add_node("tool_node", tool_node)
graph_builder.set_entry_point("model")

graph_builder.add_conditional_edges("model", tools_router)
graph_builder.add_edge("tool_node", "model")

graph = graph_builder.compile(checkpointer=memory)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Type"]
)

def serialise_ai_message_chunk(chunk):
    if isinstance(chunk, AIMessageChunk):
        return chunk.content
    else:
        raise TypeError(
            f"Object of type {type(chunk).__name__} is not correctly formatted for serialisation."
        )

async def generate_chat_responses(message: str, checkpoint_id: Optional[str] = Query(None)):
    is_new_conversation = checkpoint_id is None
    
    # Получаем текущую дату и время
    current_date = datetime.now().strftime("%Y-%m-%d")
    current_month = datetime.now().strftime("%B %Y")
    
    # Улучшаем запрос: если пользователь спрашивает о "текущей" погоде, добавляем текущую дату
    enhanced_message = message
    message_lower = message.lower()
    
    # Проверяем, упоминает ли пользователь "current", "today", "now" или похожие слова
    if any(word in message_lower for word in ["current", "today", "now", "right now", "present"]):
        # Если в запросе нет конкретной даты, добавляем информацию о текущей дате
        if not any(char.isdigit() and len([c for c in message if c.isdigit()]) > 3 for char in message):
            enhanced_message = f"{message} (Note: Today's date is {current_date}, {current_month}. Please search for current/real-time weather information, not historical data.)"
            logger.info(f"Enhanced message with current date: {enhanced_message}")

    if is_new_conversation:
        new_checkpoint_id = str(uuid4())
        config = {
            "configurable": {
                "thread_id": new_checkpoint_id
            }
        }
        
        # Добавляем системное сообщение с текущей датой в начало нового разговора
        system_msg = SystemMessage(
            content=f"Today's date is {current_date} ({current_month}). "
                   f"When users ask about 'current', 'today's', or 'real-time' weather, "
                   f"you must search for weather information for {current_date} or the current month ({current_month}), "
                   f"NOT historical dates like 2023 or past months. "
                   f"Only use historical dates if the user explicitly specifies a past date."
        )

        events = graph.astream_events(
            {
                "messages": [system_msg, HumanMessage(content=enhanced_message)]
            },
            version="v2", config=config
        )

        yield f"data: {{\"type\": \"checkpoint\", \"checkpoint_id\": \"{new_checkpoint_id}\"}}\n\n"
    else:
        config = {
            "configurable": {
                "thread_id": checkpoint_id
            }
        }
        
        # Для продолжения разговора также добавляем системное сообщение, если его еще нет
        # (хотя оно должно быть сохранено в checkpointer, но на всякий случай)
        system_msg = SystemMessage(
            content=f"Today's date is {current_date} ({current_month}). "
                   f"When users ask about 'current', 'today's', or 'real-time' weather, "
                   f"you must search for weather information for {current_date} or the current month ({current_month}), "
                   f"NOT historical dates like 2023 or past months. "
                   f"Only use historical dates if the user explicitly specifies a past date."
        )

        events = graph.astream_events(
            {
                "messages": [system_msg, HumanMessage(content=enhanced_message)]
            },
            version="v2", config=config
        )
    async for event in events:
        event_type = event["event"]

        if event_type == "on_chat_model_stream":
            chunk_content = serialise_ai_message_chunk(event["data"]["chunk"])
            safe_content = chunk_content.replace("'", "\\'").replace("\n", "\\n")
            yield f"data: {{\"type\": \"content\", \"content\": \"{safe_content}\"}}\n\n"
        elif event_type == "on_chat_model_end":
            tool_calls = event["data"]["output"].tool_calls if hasattr(event["data"]["output"], "tool_calls") else []
            search_calls = [call for call in tool_calls if call["name"] == "tavily_search_results_json"]

            if search_calls:
                search_query = search_calls[0]["args"].get("query", "")
                safe_query = search_query.replace("'", "\\'").replace("\n", "\\n")
                yield f"data: {{\"type\": \"search_start\", \"query\": \"{safe_query}\"}}\n\n"
            else:
                # Только если нет tool_calls, значит это финальный ответ - отправляем end
                yield f"data: {{\"type\": \"end\"}}\n\n"
        elif event_type == "on_tool_end" and event.get("name") == "tavily_search_results_json":
            output = event["data"]["output"]

            if isinstance(output, list):
                urls = []
                for item in output:
                    if isinstance(item, dict) and "url" in item:
                        urls.append(item["url"])

                urls_json = json.dumps(urls)
                yield f"data: {{\"type\": \"search_results\", \"urls\": \"{urls_json}\"}}\n\n"
        elif event_type == "on_chain_end" and event.get("name") == "LangGraph":
            # Когда весь граф завершился, отправляем end
            yield f"data: {{\"type\": \"end\"}}\n\n"


@app.get("/chat_stream/{message}")
async def chat_stream(message: str, checkpoint_id: Optional[str] = Query(None)):
    return StreamingResponse(
        generate_chat_responses(message, checkpoint_id),
        media_type="text/event-stream"
    )