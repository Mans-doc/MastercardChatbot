# 💳 Mastercard Chatbot - Hackathon Project

Полнофункциональный чатбот для анализа транзакционных данных с использованием NLP и генерации SQL запросов.

## 🎯 Возможности

- **NLP Engine**: Распознавание намерений и извлечение сущностей из естественного языка
- **SQL Translator**: Автоматическая генерация SQL запросов из естественного языка
- **Database Connector**: Безопасное подключение к PostgreSQL/MySQL/Snowflake
- **Response Formatter**: Форматирование результатов в текст, таблицы и графики
- **Error Handling**: Обработка ошибок и неоднозначных запросов
- **Logging & Analytics**: Логирование взаимодействий для аудита и улучшения
- **Business Analytics**: ROI анализ, прогнозы и метрики бизнес-влияния

## 🚀 Быстрый старт

### 1. Установка зависимостей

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

# Установите spaCy модель (опционально)
python -m spacy download en_core_web_sm
```

### 2. Настройка базы данных

```bash
# Создайте файл .env на основе .env.example
cp .env.example .env

# Отредактируйте .env и укажите:
# - DATABASE_URL (подключение к PostgreSQL)
# - OPENAI_API_KEY (опционально, для улучшенного NLP)
```

### 3. Инициализация базы данных

```bash
# Создайте таблицы и заполните тестовыми данными
python init_database.py
```

### 4. Запуск приложения

#### Запуск FastAPI Backend:

```bash
python main.py
# или
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend будет доступен по адресу: http://localhost:8000

#### Запуск Streamlit Frontend:

```bash
streamlit run streamlit_app.py
```

Frontend будет доступен по адресу: http://localhost:8501

## 📋 Примеры запросов

Чатбот понимает следующие типы запросов:

1. **Подсчет транзакций**:
   - "Total transactions for S1lk Pay in Q1 2024"
   - "How many transactions in Kazakhstan last year"

2. **Топ мерчанты**:
   - "Top 5 merchants by revenue in Kazakhstan last year"
   - "Best merchants by sales in October"

3. **Decline Rate**:
   - "Decline rate for CID 12345 in October"
   - "Rejection rate for transactions"

4. **Revenue**:
   - "Revenue for October 2024"
   - "Total sales in Kazakhstan"

5. **Average Transaction**:
   - "Average transaction amount in October"
   - "What is the average transaction value?"

6. **Transaction Status**:
   - "Transaction status breakdown for last month"
   - "Show me approved and declined transactions"

7. **Transactions by Currency**:
   - "Transactions in USD"
   - "Show me EUR transactions"

8. **Top Countries**:
   - "Top 10 countries by revenue"
   - "Best performing countries"

9. **Daily Statistics**:
   - "Daily statistics for last 30 days"
   - "Show me daily revenue"

10. **Monthly Statistics**:
    - "Monthly revenue comparison"
    - "Revenue per month"

11. **Merchant Statistics**:
    - "Merchant statistics for Kazakhstan"
    - "All transactions for S1lk Pay"

## 🏗️ Архитектура

```
Project-Synaps/
├── main.py                 # FastAPI backend
├── streamlit_app.py        # Streamlit frontend
├── nlp_engine.py          # NLP движок для парсинга и генерации SQL
├── query_executor.py      # Выполнение SQL запросов
├── services.py            # Бизнес-логика сервисов
├── models.py              # Модели базы данных
├── schemas.py             # Pydantic схемы
├── database.py            # Подключение к БД
├── config.py              # Конфигурация
├── init_database.py       # Инициализация БД с тестовыми данными
└── requirements.txt       # Зависимости
```

## 🔧 Технологический стек

### Backend
- **FastAPI**: Современный веб-фреймворк
- **SQLAlchemy**: ORM для работы с БД
- **PostgreSQL**: База данных

### NLP & AI
- **LangChain**: Фреймворк для работы с LLM
- **OpenAI API**: Для улучшенного NLP (опционально)
- **spaCy**: Fallback NLP библиотека

### Frontend
- **Streamlit**: Быстрое создание интерфейса
- **Plotly**: Интерактивные графики
- **Pandas**: Обработка данных

## 📊 API Endpoints

### POST /chat
Отправка запроса чатботу.

**Request:**
```json
{
  "query": "Total transactions for S1lk Pay in Q1 2024",
  "user_id": "user123"
}
```

**Response:**
```json
{
  "response_text": "...",
  "sql_query": "SELECT ...",
  "result_data": [...],
  "result_type": "table",
  "chart_type": "bar",
  "intent": "total_transactions",
  "execution_time": 0.123,
  "success": true
}
```

### GET /analytics
Получить аналитику за последние N дней.

### GET /business-metrics
Получить бизнес-метрики и ROI анализ.

## 💰 Бизнес-аналитика

Приложение включает анализ бизнес-влияния:

- **Development & Operational Costs**: Оценка затрат на разработку и эксплуатацию
- **Revenue Forecast**: Прогноз доходов на 1-3 года
- **Breakeven Analysis**: Анализ точки безубыточности
- **ROI & Payback Period**: ROI и период окупаемости
- **KPIs**: Метрики использования и продуктивности

## 🎨 Интерфейс

Streamlit интерфейс включает:

- 💬 **Chat Interface**: Интерактивный чат с историей
- 📊 **Analytics Dashboard**: Аналитика использования
- 💰 **Business Metrics**: Финансовые прогнозы и ROI
- 📈 **Visualizations**: Графики и таблицы результатов

## 🔒 Безопасность

- Безопасное подключение к БД
- Валидация входных данных через Pydantic
- Логирование всех взаимодействий
- Обработка ошибок SQL инъекций

## 📝 Логирование

Все взаимодействия логируются в таблицу `chat_logs` для:
- Аудита
- Анализа использования
- Улучшения модели

## 🧪 Тестирование

Для тестирования используйте примеры запросов:

```bash
# Пример запроса через curl
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"query": "Total transactions for S1lk Pay in Q1 2024"}'
```

## 📈 Демо для хакатона

Для демонстрации:

1. Запустите backend: `python main.py`
2. Запустите frontend: `streamlit run streamlit_app.py`
3. Используйте примеры запросов из сайдбара
4. Покажите аналитику и бизнес-метрики

## 🚧 Расширенные возможности

- [ ] Мультиязычная поддержка (Kazakh, Russian, English)
- [ ] Role-based access control
- [ ] Интеграция с Teams/Outlook
- [ ] Улучшенная обработка контекста
- [ ] Поддержка нескольких БД (Snowflake, MySQL)

## 📄 Лицензия

©2024 Mastercard. Proprietary and Confidential

## 👥 Авторы

Проект создан для хакатона Mastercard.

