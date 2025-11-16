# 📁 Структура проекта

## Основные файлы приложения

### Backend
- **`main.py`** - FastAPI backend с API endpoints
  - `/chat` - обработка запросов
  - `/analytics` - аналитика
  - `/business-metrics` - бизнес-метрики
  
### Frontend
- **`streamlit_app.py`** - Streamlit интерфейс
  - Chat interface
  - Analytics dashboard
  - Business metrics visualization

### Core Components
- **`nlp_engine.py`** - NLP движок
  - Парсинг естественного языка
  - Распознавание интентов
  - Извлечение сущностей
  - Генерация SQL запросов
  
- **`query_executor.py`** - SQL executor
  - Выполнение SQL запросов
  - Форматирование результатов
  
- **`services.py`** - Бизнес-логика
  - ChatbotService
  - AnalyticsService
  - BusinessMetricsService

### Database
- **`database.py`** - Подключение к БД
- **`models.py`** - SQLAlchemy модели
  - Transaction
  - Merchant
  - ChatLog
  - Analytics
  
- **`schemas.py`** - Pydantic схемы для валидации

### Configuration
- **`config.py`** - Настройки приложения
- **`env_template.txt`** - Шаблон для .env файла
- **`requirements.txt`** - Python зависимости

### Initialization & Testing
- **`init_database.py`** - Инициализация БД с тестовыми данными
- **`test_api.py`** - Тестирование API endpoints

### Scripts
- **`run_demo.bat`** - Скрипт запуска для Windows
- **`run_demo.sh`** - Скрипт запуска для Linux/Mac

### Documentation
- **`README.md`** - Основная документация
- **`SETUP.md`** - Подробная инструкция по установке
- **`QUICKSTART.md`** - Быстрый старт
- **`DEMO.md`** - Руководство по демонстрации
- **`ARCHITECTURE.md`** - Архитектура системы
- **`PROJECT_FILES.md`** - Этот файл

## Структура файлов

```
Project-Synaps/
│
├── Backend & API
│   ├── main.py                 # FastAPI backend
│   ├── services.py             # Business logic
│   ├── nlp_engine.py          # NLP processing
│   └── query_executor.py      # SQL execution
│
├── Frontend
│   └── streamlit_app.py        # Streamlit UI
│
├── Database
│   ├── database.py             # DB connection
│   ├── models.py               # DB models
│   └── schemas.py              # Pydantic schemas
│
├── Configuration
│   ├── config.py               # App settings
│   ├── env_template.txt        # Environment template
│   └── requirements.txt        # Dependencies
│
├── Setup & Testing
│   ├── init_database.py        # DB initialization
│   ├── test_api.py             # API testing
│   ├── run_demo.bat            # Windows demo script
│   └── run_demo.sh             # Linux/Mac demo script
│
└── Documentation
    ├── README.md               # Main documentation
    ├── SETUP.md                # Setup guide
    ├── QUICKSTART.md           # Quick start
    ├── DEMO.md                 # Demo guide
    ├── ARCHITECTURE.md         # Architecture
    └── PROJECT_FILES.md        # This file
```

## Назначение компонентов

### NLP Engine (`nlp_engine.py`)
- Парсит естественный язык
- Распознает интенты (intent recognition)
- Извлекает сущности (entity extraction)
- Генерирует SQL запросы
- Поддерживает fallback на regex, если OpenAI недоступен

### Query Executor (`query_executor.py`)
- Безопасно выполняет SQL запросы
- Форматирует результаты
- Определяет тип ответа (text, table, chart)

### Services (`services.py`)
- **ChatbotService**: Основная обработка запросов
- **AnalyticsService**: Расчет аналитики использования
- **BusinessMetricsService**: ROI анализ и прогнозы

### Models (`models.py`)
- **Transaction**: Транзакционные данные
- **Merchant**: Данные о мерчантах
- **ChatLog**: Логирование взаимодействий
- **Analytics**: Агрегированная аналитика

### Frontend (`streamlit_app.py`)
- Интерактивный чат интерфейс
- Отображение результатов
- Визуализация данных (графики, таблицы)
- Analytics dashboard
- Business metrics visualization

## Зависимости

Основные библиотеки:
- **FastAPI**: Web framework
- **Streamlit**: Frontend framework
- **SQLAlchemy**: ORM
- **Pydantic**: Validation
- **PostgreSQL**: Database
- **spaCy**: NLP (optional)
- **LangChain**: LLM framework (optional)
- **OpenAI API**: Enhanced NLP (optional)
- **Plotly**: Visualizations

## Следующие шаги

1. Настройте `.env` файл из `env_template.txt`
2. Установите зависимости: `pip install -r requirements.txt`
3. Инициализируйте БД: `python init_database.py`
4. Запустите backend: `python main.py`
5. Запустите frontend: `streamlit run streamlit_app.py`

Подробнее в `QUICKSTART.md` и `SETUP.md`.

