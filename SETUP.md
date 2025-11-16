# 🚀 Инструкция по установке

## Требования

- Python 3.8+
- PostgreSQL (или Docker для запуска PostgreSQL)
- OpenAI API Key (опционально, для улучшенного NLP)

## Шаг 1: Установка зависимостей

```bash
# Создайте виртуальное окружение
python -m venv venv

# Активируйте виртуальное окружение
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Установите spaCy модель (опционально, но рекомендуется)
python -m spacy download en_core_web_sm
```

## Шаг 2: Настройка базы данных

### Вариант A: Использование Docker (рекомендуется)

```bash
# Запустите PostgreSQL в Docker
docker run --name mastercard-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=mastercard_chatbot \
  -p 5432:5432 \
  -d postgres:15

# DATABASE_URL будет: postgresql://postgres:postgres@localhost:5432/mastercard_chatbot
```

### Вариант B: Локальный PostgreSQL

1. Установите PostgreSQL
2. Создайте базу данных:
   ```sql
   CREATE DATABASE mastercard_chatbot;
   ```

## Шаг 3: Настройка конфигурации

Создайте файл `.env` в корне проекта:

```bash
# Скопируйте пример
cp .env.example .env
```

Отредактируйте `.env`:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mastercard_chatbot

# OpenAI API (опционально, для улучшенного NLP)
OPENAI_API_KEY=your_openai_api_key_here

# Application Settings
APP_NAME=Mastercard Chatbot
APP_ENV=development
DEBUG=True
```

## Шаг 4: Инициализация базы данных

```bash
# Создайте таблицы и заполните тестовыми данными
python init_database.py
```

Это создаст:
- Таблицы: `transactions`, `merchants`, `chat_logs`, `analytics`
- 10 тестовых мерчантов
- 2000 тестовых транзакций

## Шаг 5: Запуск приложения

### Запуск Backend (FastAPI)

В одном терминале:

```bash
python main.py
# или
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend будет доступен по адресу: http://localhost:8000

API документация: http://localhost:8000/docs

### Запуск Frontend (Streamlit)

В другом терминале:

```bash
streamlit run streamlit_app.py
```

Frontend будет доступен по адресу: http://localhost:8501

## Быстрый запуск (Windows)

```bash
# Запустите скрипт
run_demo.bat
```

## Быстрый запуск (Linux/Mac)

```bash
# Сделайте скрипт исполняемым
chmod +x run_demo.sh

# Запустите скрипт
./run_demo.sh
```

## Проверка работы

1. Откройте Streamlit интерфейс: http://localhost:8501
2. Используйте пример запроса: "Total transactions for S1lk Pay in Q1 2024"
3. Проверьте ответ и визуализацию

## Возможные проблемы

### Ошибка подключения к БД

Убедитесь, что:
- PostgreSQL запущен
- `DATABASE_URL` в `.env` правильный
- База данных создана

### Ошибка импорта spaCy

```bash
python -m spacy download en_core_web_sm
```

### OpenAI API не работает

Это нормально - приложение работает и без OpenAI, используя fallback парсинг на основе regex.

## Тестирование API напрямую

```bash
# Тестовый запрос через curl
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Total transactions for S1lk Pay in Q1 2024"
  }'

# Проверка аналитики
curl "http://localhost:8000/analytics?days=30"

# Проверка бизнес-метрик
curl "http://localhost:8000/business-metrics"
```

## Структура проекта

```
Project-Synaps/
├── main.py                 # FastAPI backend
├── streamlit_app.py        # Streamlit frontend
├── nlp_engine.py          # NLP движок
├── query_executor.py      # SQL executor
├── services.py            # Бизнес-логика
├── models.py              # Модели БД
├── schemas.py             # Pydantic схемы
├── database.py            # Подключение к БД
├── config.py              # Конфигурация
├── init_database.py       # Инициализация БД
├── requirements.txt       # Зависимости
└── README.md              # Документация
```

## Дальнейшие шаги

1. Настройте OpenAI API для улучшенного NLP
2. Добавьте больше тестовых данных
3. Настройте production окружение
4. Добавьте аутентификацию и авторизацию

