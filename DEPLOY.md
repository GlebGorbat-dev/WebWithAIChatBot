# Инструкция по деплою на Render.com

## Шаг 1: Создание GitHub репозитория

1. Зайдите на https://github.com
2. Нажмите "New repository" (или "+" → "New repository")
3. Заполните:
   - **Repository name**: `CapstoneAIprod` (или любое другое имя)
   - **Description**: (опционально)
   - **Visibility**: Public или Private (Render.com поддерживает оба)
   - НЕ добавляйте README, .gitignore или лицензию (у нас уже есть файлы)
4. Нажмите "Create repository"

## Шаг 2: Загрузка кода на GitHub

Выполните следующие команды в терминале из корня проекта:

```bash
cd /Users/glebgorbat/PycharmProjects/CapstoneAIprod

# Инициализируем git (если еще не сделано)
git init

# Добавляем все файлы
git add .

# Создаем первый коммит
git commit -m "Initial commit"

# Добавляем remote (замените YOUR_USERNAME на ваш GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/CapstoneAIprod.git

# Переименуем ветку в main (если нужно)
git branch -M main

# Загружаем на GitHub
git push -u origin main
```

## Шаг 3: Деплой Backend на Render.com

1. Зайдите на https://dashboard.render.com
2. Нажмите "New +" → "Web Service"
3. Подключите ваш GitHub репозиторий
4. Настройки:
   - **Name**: `perplexity-api` (или как у вас уже есть)
   - **Environment**: `Python 3`
   - **Root Directory**: `server`
   - **Build Command**: `pip install -r ../requirements.txt`
   - **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
5. Environment Variables:
   - `OPENAI_API_KEY` - ваш ключ OpenAI
   - `TAVILY_API_KEY` - ваш ключ Tavily
6. Нажмите "Create Web Service"

## Шаг 4: Деплой Frontend на Render.com

1. На https://dashboard.render.com нажмите "New +" → "Web Service"
2. Подключите тот же GitHub репозиторий
3. Настройки:
   - **Name**: `perplexity-ui`
   - **Environment**: `Node`
   - **Root Directory**: `client`
   - **Build Command**: `npm install && npm run build`
   - **Start Command**: `npm start`
4. Environment Variables:
   - **Key**: `NEXT_PUBLIC_API_URL`
   - **Value**: `https://perplexity-latest-gxed.onrender.com` (или ваш URL backend)
5. Нажмите "Create Web Service"

## Альтернатива: Использование render.yaml

Если вы хотите использовать Blueprint (render.yaml), то после загрузки на GitHub:

1. На Render.com нажмите "New +" → "Blueprint"
2. Выберите ваш репозиторий
3. Render.com автоматически найдет `render.yaml` и создаст все сервисы

## Важно:

- После деплоя frontend получит свой URL (например, `https://perplexity-ui.onrender.com`)
- Убедитесь, что в переменной `NEXT_PUBLIC_API_URL` указан правильный URL вашего backend
- Если URL backend изменится, обновите переменную окружения в настройках frontend сервиса

