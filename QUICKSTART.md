# ⚡ Быстрый старт

## 5-минутный запуск для демо

### 1. Установка (2 минуты)

```bash
# Создайте и активируйте виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Установите зависимости
pip install -r requirements.txt
```

### 2. Настройка БД (1 минута)

**Вариант A: Docker (рекомендуется)**
```bash
docker run --name mastercard-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=mastercard_chatbot \
  -p 5432:5432 \
  -d postgres:15
```

**Вариант B: Локальный PostgreSQL**
- Создайте БД: `CREATE DATABASE mastercard_chatbot;`

**Создайте .env файл:**
```bash
# Скопируйте шаблон
copy env_template.txt .env  # Windows
# cp env_template.txt .env  # Linux/Mac

# Отредактируйте DATABASE_URL в .env
```

### 3. Инициализация (1 минута)

```bash
# Создайте таблицы и заполните тестовыми данными
python init_database.py
```

### 4. Запуск (1 минута)

**Терминал 1 - Backend:**
```bash
python main.py
```

**Терминал 2 - Frontend:**
```bash
streamlit run streamlit_app.py
```

### 5. Тестирование

Откройте браузер: http://localhost:8501

**Попробуйте запросы:**
- "Total transactions for S1lk Pay in Q1 2024"
- "Top 5 merchants by revenue in Kazakhstan last year"
- "Decline rate for CID 12345 in October"

## Готово! 🎉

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
├── test_api.py            # Тестирование API
├── requirements.txt       # Зависимости
├── README.md              # Основная документация
├── SETUP.md               # Подробная установка
├── DEMO.md                # Руководство по демо
├── ARCHITECTURE.md        # Архитектура системы
└── QUICKSTART.md          # Этот файл
```

## Полезные команды

```bash
# Тестирование API
python test_api.py

# Быстрый запуск (Windows)
run_demo.bat

# Быстрый запуск (Linux/Mac)
chmod +x run_demo.sh
./run_demo.sh
```

## Возможные проблемы

**Ошибка подключения к БД:**
- Проверьте, что PostgreSQL запущен
- Проверьте DATABASE_URL в .env

**Модуль не найден:**
- Убедитесь, что venv активирован
- Переустановите: `pip install -r requirements.txt`

**spaCy модель не найдена:**
- `python -m spacy download en_core_web_sm`
- Это опционально, приложение работает и без неё

## Дополнительная информация

- 📖 Полная документация: `README.md`
- 🔧 Установка: `SETUP.md`
- 🎬 Демо: `DEMO.md`
- 🏗️ Архитектура: `ARCHITECTURE.md`

