# 🚀 ИНСТРУКЦИЯ ПО ЗАПУСКУ

## Пошаговая инструкция для Windows

### Шаг 1: Установка зависимостей

```powershell
# Создайте виртуальное окружение (если еще не создано)
python -m venv venv

# Активируйте виртуальное окружение
venv\Scripts\activate

# Установите зависимости
pip install -r requirements.txt

# Опционально: установите spaCy модель (не обязательно)
python -m spacy download en_core_web_sm
```

### Шаг 2: Настройка базы данных

**Вариант A: Использование Docker (самый простой способ)**

```powershell
# Запустите PostgreSQL в Docker
docker run --name mastercard-postgres `
  -e POSTGRES_PASSWORD=postgres `
  -e POSTGRES_DB=mastercard_chatbot `
  -p 5432:5432 `
  -d postgres:15
```

**Вариант B: Локальный PostgreSQL**

Если у вас уже установлен PostgreSQL:
1. Создайте базу данных: `CREATE DATABASE mastercard_chatbot;`
2. Отредактируйте файл `.env` и укажите правильный `DATABASE_URL`

### Шаг 3: Создание файла .env

Файл `.env` уже создан из шаблона. Откройте его и при необходимости измените:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mastercard_chatbot
OPENAI_API_KEY=your_openai_api_key_here  # Опционально
```

### Шаг 4: Инициализация базы данных

```powershell
# Убедитесь, что виртуальное окружение активировано
venv\Scripts\activate

# Создайте таблицы и заполните тестовыми данными
python init_database.py
```

Это создаст:
- Таблицы в базе данных
- 10 тестовых мерчантов
- 2000 тестовых транзакций

### Шаг 5: Запуск приложения

**Откройте ДВА терминала:**

#### Терминал 1 - Backend (FastAPI):

```powershell
# Активируйте виртуальное окружение
venv\Scripts\activate

# Запустите backend
python main.py
```

Backend будет доступен по адресу: **http://localhost:8000**

#### Терминал 2 - Frontend (Streamlit):

```powershell
# Активируйте виртуальное окружение
venv\Scripts\activate

# Запустите frontend
streamlit run streamlit_app.py
```

Frontend будет доступен по адресу: **http://localhost:8501**

### Шаг 6: Использование

1. Откройте браузер: **http://localhost:8501**
2. Попробуйте примеры запросов:
   - "Total transactions for S1lk Pay in Q1 2024"
   - "Top 5 merchants by revenue in Kazakhstan last year"
   - "Decline rate for CID 12345 in October"

## 🎯 Быстрый запуск (одной командой)

Если у вас уже все установлено:

```powershell
run_demo.bat
```

## 📊 Проверка работы

### Проверка API:

Откройте в браузере: **http://localhost:8000/docs**

Или запустите тесты:

```powershell
python test_api.py
```

### Проверка Frontend:

Откройте в браузере: **http://localhost:8501**

## ⚠️ Возможные проблемы

### Проблема: Ошибка подключения к базе данных

**Решение:**
1. Проверьте, что PostgreSQL запущен
2. Проверьте `DATABASE_URL` в файле `.env`
3. Убедитесь, что база данных `mastercard_chatbot` существует

### Проблема: Модуль не найден

**Решение:**
```powershell
# Убедитесь, что виртуальное окружение активировано
venv\Scripts\activate

# Переустановите зависимости
pip install -r requirements.txt
```

### Проблема: Порт уже занят

**Решение:**
- Backend: измените `PORT` в файле `.env` или `config.py`
- Frontend: Streamlit автоматически найдет свободный порт

### Проблема: spaCy модель не найдена

**Решение:**
```powershell
python -m spacy download en_core_web_sm
```

Это опционально - приложение работает и без spaCy модели.

## 📝 Что дальше?

1. ✅ Откройте Streamlit: http://localhost:8501
2. ✅ Попробуйте примеры запросов
3. ✅ Проверьте аналитику в сайдбаре
4. ✅ Посмотрите бизнес-метрики и ROI

## 🎬 Для демонстрации

Смотрите файл `DEMO.md` для сценария демонстрации на хакатоне.

---

**Удачи! 🚀**

