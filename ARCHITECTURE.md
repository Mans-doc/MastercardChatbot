# 🏗️ Архитектура системы

## Общая схема

```
┌─────────────┐
│   User      │
│  (Browser)  │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────────────────────────────┐
│     Streamlit Frontend              │
│  - Chat Interface                   │
│  - Analytics Dashboard              │
│  - Business Metrics                 │
│  - Visualizations                   │
└──────┬──────────────────────────────┘
       │ HTTP API
       ▼
┌─────────────────────────────────────┐
│     FastAPI Backend                 │
│  - /chat                            │
│  - /analytics                       │
│  - /business-metrics                │
└──────┬──────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│     Business Logic Layer            │
│  - ChatbotService                   │
│  - AnalyticsService                 │
│  - BusinessMetricsService           │
└──────┬──────────────────────────────┘
       │
       ├──────────────────┬──────────────────┐
       ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  NLP Engine  │  │ Query        │  │ Database     │
│  - Parse     │  │ Executor     │  │ Models       │
│  - Intent    │  │ - Execute    │  │ - Transactions│
│  - Entities  │  │ - Format     │  │ - Merchants  │
│  - SQL Gen   │  │              │  │ - ChatLogs   │
└──────────────┘  └──────┬───────┘  └──────┬───────┘
                         │                  │
                         └────────┬─────────┘
                                  ▼
                         ┌──────────────────┐
                         │   PostgreSQL     │
                         │   Database       │
                         └──────────────────┘
```

## Компоненты системы

### 1. Frontend Layer (Streamlit)

**Файл:** `streamlit_app.py`

**Ответственность:**
- Пользовательский интерфейс
- Отображение результатов
- Визуализация данных
- Интерактивный чат

**Технологии:**
- Streamlit
- Plotly (графики)
- Pandas (обработка данных)
- Requests (API клиент)

### 2. API Layer (FastAPI)

**Файл:** `main.py`

**Endpoints:**
- `POST /chat` - обработка запросов
- `GET /analytics` - получение аналитики
- `GET /business-metrics` - бизнес-метрики
- `GET /health` - health check

**Технологии:**
- FastAPI
- SQLAlchemy (ORM)
- Pydantic (валидация)

### 3. Business Logic Layer

**Файл:** `services.py`

**Сервисы:**

#### ChatbotService
- Обработка пользовательских запросов
- Координация между NLP и Query Executor
- Логирование взаимодействий

#### AnalyticsService
- Расчет аналитики использования
- Статистика по запросам
- Top intents анализ

#### BusinessMetricsService
- Расчет ROI
- Breakeven analysis
- Revenue forecasting

### 4. NLP Engine

**Файл:** `nlp_engine.py`

**Класс:** `NLPEngine`

**Функции:**
- `parse_query()` - парсинг естественного языка
- `generate_sql()` - генерация SQL запросов
- `_extract_entities()` - извлечение сущностей
- `_detect_intent()` - определение намерения

**Подход:**
1. Regex-based parsing (fallback)
2. spaCy для NLP (опционально)
3. LangChain + OpenAI для сложных случаев (опционально)

**Поддерживаемые интенты:**
- `total_transactions` - подсчет транзакций
- `revenue` - доход
- `decline_rate` - процент отклонений
- `top_merchants_by_revenue` - топ мерчанты
- `transactions_by_cid` - транзакции по CID

### 5. Query Executor

**Файл:** `query_executor.py`

**Класс:** `QueryExecutor`

**Функции:**
- `execute_query()` - выполнение SQL
- `format_response()` - форматирование результатов

**Безопасность:**
- Параметризованные запросы через SQLAlchemy
- Валидация через Pydantic
- SQL генерируется внутренним движком, не от пользователя

### 6. Database Layer

**Файлы:** `database.py`, `models.py`

**Модели:**

#### Transaction
- Хранение транзакционных данных
- Индексы на часто используемых полях

#### Merchant
- Данные о мерчантах
- Связь с транзакциями

#### ChatLog
- Логирование всех взаимодействий
- Для аудита и улучшения

#### Analytics
- Агрегированная аналитика
- Для быстрого доступа к метрикам

## Поток обработки запроса

```
1. User Input
   ↓
2. Streamlit Frontend
   ↓ HTTP POST /chat
3. FastAPI Backend
   ↓
4. ChatbotService.process_query()
   ↓
5. NLPEngine.parse_query()
   ├─ Extract entities
   └─ Detect intent
   ↓
6. NLPEngine.generate_sql()
   └─ Generate SQL query
   ↓
7. QueryExecutor.execute_query()
   └─ Execute SQL
   ↓
8. QueryExecutor.format_response()
   └─ Format results
   ↓
9. ChatbotService logs interaction
   ↓
10. Return ChatResponse
    ↓
11. Streamlit displays result
```

## Безопасность

### Защита от SQL Injection
- Все SQL запросы генерируются внутренним движком
- Пользовательский ввод валидируется через Pydantic
- Использование параметризованных запросов SQLAlchemy

### Валидация данных
- Pydantic схемы для всех входных данных
- Type checking на всех уровнях

### Логирование
- Все взаимодействия логируются
- Ошибки отслеживаются
- Аудит trail для compliance

## Масштабируемость

### Горизонтальное масштабирование
- FastAPI поддерживает async/await
- Stateless API design
- Можно добавить load balancer

### Вертикальное масштабирование
- Оптимизация запросов к БД
- Кэширование часто используемых запросов
- Индексы на ключевых полях

### База данных
- PostgreSQL может масштабироваться
- Read replicas для аналитики
- Connection pooling через SQLAlchemy

## Расширяемость

### Добавление новых интентов
1. Добавить паттерны в `intent_patterns`
2. Добавить обработку в `generate_sql()`
3. Добавить форматирование в `format_response()`

### Интеграция с другими БД
- SQLAlchemy поддерживает множество БД
- Изменить `DATABASE_URL` в конфиге
- SQL запросы могут потребовать адаптации

### Улучшение NLP
- Fine-tuning на исторических данных
- Добавление контекста в диалогах
- Мультиязычная поддержка

## Технологический стек

### Backend
- **FastAPI**: Современный async веб-фреймворк
- **SQLAlchemy**: ORM для работы с БД
- **Pydantic**: Валидация данных и схемы

### NLP & AI
- **spaCy**: NLP библиотека (fallback)
- **LangChain**: Фреймворк для LLM
- **OpenAI API**: Для улучшенного NLP (опционально)

### Database
- **PostgreSQL**: Основная БД
- **SQLAlchemy**: ORM и query builder

### Frontend
- **Streamlit**: Быстрое создание UI
- **Plotly**: Интерактивные графики
- **Pandas**: Обработка данных

### Utilities
- **python-dotenv**: Управление переменными окружения
- **loguru**: Логирование
- **requests**: HTTP клиент

## Deployment

### Development
```bash
python main.py
streamlit run streamlit_app.py
```

### Production
- FastAPI через Gunicorn/Uvicorn
- Streamlit через Streamlit Cloud или сервер
- PostgreSQL на managed service
- Environment variables через secrets manager

## Мониторинг

### Логи
- Все запросы логируются в БД
- Ошибки отслеживаются
- Execution time измеряется

### Метрики
- Total queries
- Success rate
- Average response time
- Top intents

### Алерты
- High error rate
- Slow response times
- Database connection issues

