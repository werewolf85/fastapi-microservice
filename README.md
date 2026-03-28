# Async Microservice with Task Queue

Микросервис на FastAPI для обработки асинхронных задач (например, генерация отчетов, отправка email, обработка изображений).

## Features

- ⚡ Асинхронный FastAPI (асинхронные обработчики)
- 📧 Отправка email (SMTP)
- 📄 Генерация PDF (ReportLab)
- 🗂️ Хранение задач в SQLite (или Redis для продакшена)
- 🧪 Встроенные тесты
- 🐳 Docker
- 📊 Мониторинг: статус задач, логи

## Быстрый старт

```bash
git clone <this repo>
cd fastapi_microservice
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Скопируй .env и настрой
cp .env.example .env

# Запуск
uvicorn src.main:app --reload
```

Открой: http://localhost:8000/docs (Swagger UI)

## API Endpoints

- `POST /tasks/` — создать задачу
- `GET /tasks/{id}` — статус задачи
- `GET /tasks/` — список задач
- `GET /health` — проверка здоровья сервиса

## Пример задачи (JSON)

```json
{
  "type": "send_email",
  "params": {
    "to": "test@example.com",
    "subject": "Привет",
    "body": "Текст письма"
  }
}
```

## Запуск в Docker

```bash
docker-compose up --build
```

## Структура проекта

```
fastapi_microservice/
├── src/
│   ├── main.py              # FastAPI приложение
│   ├── models.py            # Pydantic модели
│   ├── database.py          # Подключение к БД
│   ├── tasks.py             # Обработчики задач
│   ├── schemas.py           # Схемы запросов/ответов
│   ├── config.py            # Конфиг
│   └── workers.py           # Фоновые воркеры
├── .github/workflows/ci.yml
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
└── README.md
```

## Лицензия
MIT