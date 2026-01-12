# CapstoneAIprod

Веб-приложение с AI-ассистентом на базе LangGraph и Next.js.

## Структура проекта

- `server/` - Backend на FastAPI с LangGraph
- `client/` - Frontend на Next.js

## Запуск проекта

### 1. Запуск сервера (Backend)

Откройте терминал и выполните:

```bash
cd server
../.venv/bin/uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Или используйте скрипт запуска:

```bash
cd server
./run.sh
```

Сервер будет доступен по адресу: `http://127.0.0.1:8000`

### 2. Запуск клиента (Frontend)

Откройте **второй терминал** и выполните:

```bash
cd client
npm run dev
```

Клиент будет доступен по адресу: `http://localhost:3000`

## Требования

### Backend:
- Python 3.12+
- Виртуальное окружение `.venv` с установленными зависимостями из `requirements.txt`

### Frontend:
- Node.js и npm
- Установленные зависимости (`npm install`)

## Переменные окружения

Создайте файл `.env` в папке `server/` со следующими переменными:

```
OPENAI_API_KEY=your_openai_api_key
TAVILY_API_KEY=your_tavily_api_key
```

## Примечания

- Сервер должен быть запущен перед клиентом
- Клиент настроен на подключение к `http://127.0.0.1:8000` по умолчанию
- Для изменения адреса сервера используйте переменную окружения `NEXT_PUBLIC_API_URL` в клиенте

