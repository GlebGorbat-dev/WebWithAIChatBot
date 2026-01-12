# Настройка запуска проекта в PyCharm

## Способ 1: Автоматические конфигурации (рекомендуется)

Конфигурации запуска уже созданы в `.idea/runConfigurations/`. После перезагрузки проекта они должны появиться в выпадающем списке конфигураций запуска.

## Способ 2: Создание конфигураций вручную

### 1. Конфигурация для FastAPI сервера

1. В верхней панели PyCharm нажмите на выпадающий список конфигураций (рядом с кнопкой Run)
2. Выберите **"Edit Configurations..."**
3. Нажмите **"+"** → **"Python"**
4. Настройте:
   - **Name**: `FastAPI Server`
   - **Script path**: выберите `$PROJECT_DIR$/.venv/bin/uvicorn`
   - **Parameters**: `app:app --reload --host 127.0.0.1 --port 8000`
   - **Working directory**: `$PROJECT_DIR$/server`
   - **Python interpreter**: выберите интерпретатор из `.venv`
   - **Environment variables**: (опционально) добавьте переменные из `.env`

### 2. Конфигурация для Next.js клиента

1. В том же окне **"Edit Configurations..."**
2. Нажмите **"+"** → **"npm"**
3. Настройте:
   - **Name**: `Next.js Client`
   - **package.json**: `$PROJECT_DIR$/client/package.json`
   - **Command**: `run`
   - **Scripts**: `dev`

### 3. Compound конфигурация (запуск обоих одновременно)

1. В окне **"Edit Configurations..."**
2. Нажмите **"+"** → **"Compound"**
3. Настройте:
   - **Name**: `Start All`
   - **Add configurations**: выберите `FastAPI Server` и `Next.js Client`

## Запуск

После создания конфигураций:

1. **Запуск сервера**: выберите `FastAPI Server` и нажмите Run (▶️)
2. **Запуск клиента**: выберите `Next.js Client` и нажмите Run (▶️)
3. **Запуск обоих**: выберите `Start All` и нажмите Run (▶️)

## Альтернативный способ: Запуск через терминалы в PyCharm

1. Откройте встроенный терминал PyCharm: **View → Tool Windows → Terminal**
2. Запустите сервер:
   ```bash
   cd server
   ../.venv/bin/uvicorn app:app --reload --host 127.0.0.1 --port 8000
   ```
3. Откройте второй терминал: нажмите **"+"** в терминале
4. Запустите клиент:
   ```bash
   cd client
   npm run dev
   ```

## Проверка

- Сервер должен быть доступен: http://127.0.0.1:8000
- Клиент должен быть доступен: http://localhost:3000
- API документация: http://127.0.0.1:8000/docs

