# 🐘 Настройка PostgreSQL для Mastercard Chatbot

## Вариант 1: Автоматическая настройка (рекомендуется)

Запустите скрипт настройки:

```powershell
# Убедитесь, что виртуальное окружение активировано
venv\Scripts\activate

# Запустите скрипт настройки
python setup_postgres.py
```

Скрипт:
- Проверит подключение к PostgreSQL
- Создаст базу данных `mastercard_chatbot` если её нет
- Настроит файл `.env` с правильными параметрами
- Протестирует подключение

## Вариант 2: Ручная настройка

### Шаг 1: Установка PostgreSQL (если еще не установлен)

1. Скачайте PostgreSQL: https://www.postgresql.org/download/windows/
2. Установите PostgreSQL (запомните пароль для пользователя `postgres`)
3. Убедитесь, что служба PostgreSQL запущена:
   - Откройте "Службы" (Services)
   - Найдите "postgresql-x64-XX"
   - Убедитесь, что статус "Выполняется"

### Шаг 2: Создание базы данных

Откройте **psql** (или pgAdmin):

**Через psql:**
```powershell
# Подключитесь к PostgreSQL
psql -U postgres

# В psql выполните:
CREATE DATABASE mastercard_chatbot;

# Проверьте создание
\l

# Выход
\q
```

**Через pgAdmin:**
1. Откройте pgAdmin
2. Подключитесь к серверу PostgreSQL
3. Правой кнопкой на "Databases" → "Create" → "Database"
4. Имя: `mastercard_chatbot`
5. Нажмите "Save"

### Шаг 3: Настройка .env файла

Откройте файл `.env` и укажите правильный `DATABASE_URL`:

```env
# Формат: postgresql://username:password@host:port/database_name
DATABASE_URL=postgresql://postgres:ВАШ_ПАРОЛЬ@localhost:5432/mastercard_chatbot
```

**Пример:**
```env
DATABASE_URL=postgresql://postgres:mypassword@localhost:5432/mastercard_chatbot
```

**Важно:** Замените `ВАШ_ПАРОЛЬ` на ваш реальный пароль от PostgreSQL!

### Шаг 4: Проверка подключения

```powershell
python setup_postgres.py
```

Или вручную через Python:

```python
from sqlalchemy import create_engine
engine = create_engine('postgresql://postgres:password@localhost:5432/mastercard_chatbot')
with engine.connect() as conn:
    print("✅ Подключение успешно!")
```

### Шаг 5: Инициализация базы данных

После успешной настройки:

```powershell
python init_database.py
```

## Вариант 3: Docker (самый простой)

Если у вас установлен Docker:

```powershell
# Запустите PostgreSQL в Docker
docker run --name mastercard-postgres `
  -e POSTGRES_PASSWORD=postgres `
  -e POSTGRES_DB=mastercard_chatbot `
  -p 5432:5432 `
  -d postgres:15

# Проверьте, что контейнер запущен
docker ps

# Настройте .env файл:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mastercard_chatbot
```

## Проверка установки PostgreSQL

### Проверка через PowerShell:

```powershell
# Проверка версии (если в PATH)
psql --version

# Проверка службы
Get-Service -Name "*postgres*"
```

### Проверка через Services:

1. Нажмите `Win + R`
2. Введите `services.msc`
3. Найдите `postgresql-x64-XX`
4. Убедитесь, что статус "Выполняется"

## Возможные проблемы

### Проблема: psql не найден

**Решение:**
- Добавьте PostgreSQL в PATH:
  - Обычно: `C:\Program Files\PostgreSQL\XX\bin`
- Или используйте полный путь:
  ```powershell
  & "C:\Program Files\PostgreSQL\15\bin\psql.exe" -U postgres
  ```

### Проблема: Ошибка подключения (password authentication failed)

**Решение:**
1. Проверьте пароль в `.env` файле
2. Попробуйте сбросить пароль:
   ```sql
   ALTER USER postgres PASSWORD 'new_password';
   ```

### Проблема: База данных уже существует

**Решение:**
- Это нормально, можно использовать существующую БД
- Или удалите и создайте заново:
  ```sql
  DROP DATABASE mastercard_chatbot;
  CREATE DATABASE mastercard_chatbot;
  ```

### Проблема: Порт 5432 занят

**Решение:**
- Проверьте, что запущен только один экземпляр PostgreSQL
- Или измените порт в `postgresql.conf` и обновите `DATABASE_URL`

## Следующие шаги

После успешной настройки:

1. ✅ Запустите инициализацию БД: `python init_database.py`
2. ✅ Запустите backend: `python main.py`
3. ✅ Запустите frontend: `streamlit run streamlit_app.py`

## Полезные команды PostgreSQL

```sql
-- Список всех баз данных
\l

-- Подключение к базе данных
\c mastercard_chatbot

-- Список всех таблиц
\dt

-- Описание таблицы
\d transactions

-- Выход
\q
```

## Безопасность

⚠️ **Важно:**
- Не коммитьте файл `.env` в git (он уже в `.gitignore`)
- Используйте сильные пароли в production
- Ограничьте доступ к PostgreSQL только локальным подключениям для разработки

