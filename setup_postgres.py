"""
Скрипт для настройки PostgreSQL базы данных для Mastercard Chatbot.
"""
import os
import sys
import subprocess
import io
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError

# Настройка кодировки для Windows
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def check_postgres_connection(database_url: str):
    """Проверка подключения к PostgreSQL."""
    try:
        engine = create_engine(database_url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✅ Успешное подключение к PostgreSQL!")
            print(f"   Версия: {version[:50]}...")
            return True
    except OperationalError as e:
        print(f"❌ Ошибка подключения: {e}")
        return False
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        return False

def create_database(database_url: str, db_name: str = "mastercard_chatbot"):
    """Создание базы данных если она не существует."""
    try:
        # Подключаемся к базе postgres для создания новой БД
        admin_url = database_url.rsplit('/', 1)[0] + '/postgres'
        engine = create_engine(admin_url)
        
        with engine.connect() as conn:
            # Проверяем, существует ли база данных
            result = conn.execute(
                text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
            )
            exists = result.fetchone()
            
            if exists:
                print(f"✅ База данных '{db_name}' уже существует")
            else:
                # Создаем базу данных
                conn.execute(text("COMMIT"))  # Завершаем транзакцию
                conn.execute(text(f"CREATE DATABASE {db_name}"))
                conn.commit()
                print(f"✅ База данных '{db_name}' успешно создана!")
        
        return True
    except Exception as e:
        print(f"❌ Ошибка при создании базы данных: {e}")
        print(f"   Попробуйте создать базу данных вручную:")
        print(f"   psql -U postgres -c 'CREATE DATABASE {db_name};'")
        return False

def main():
    """Основная функция настройки."""
    print("=" * 60)
    print("🔧 Настройка PostgreSQL для Mastercard Chatbot")
    print("=" * 60)
    print()
    
    # Получаем параметры подключения из .env или запрашиваем у пользователя
    if os.path.exists('.env'):
        from dotenv import load_dotenv
        load_dotenv()
        database_url = os.getenv('DATABASE_URL', '')
        
        if database_url:
            print(f"📝 Найден DATABASE_URL в .env файле")
            print(f"   {database_url.replace('postgresql://', 'postgresql://***:***@')}")
    else:
        database_url = ''
    
    if not database_url:
        print("⚠️  DATABASE_URL не найден в .env файле")
        print()
        print("Введите параметры подключения к PostgreSQL:")
        
        host = input("Host [localhost]: ").strip() or "localhost"
        port = input("Port [5432]: ").strip() or "5432"
        username = input("Username [postgres]: ").strip() or "postgres"
        password = input("Password: ").strip()
        db_name = input("Database name [mastercard_chatbot]: ").strip() or "mastercard_chatbot"
        
        if not password:
            print("❌ Пароль обязателен!")
            return
        
        database_url = f"postgresql://{username}:{password}@{host}:{port}/{db_name}"
        
        # Сохраняем в .env файл
        print()
        print("💾 Сохранение настроек в .env файл...")
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(f"# Database Configuration\n")
            f.write(f"DATABASE_URL={database_url}\n")
            f.write(f"\n")
            f.write(f"# OpenAI API (optional)\n")
            f.write(f"OPENAI_API_KEY=your_openai_api_key_here\n")
            f.write(f"\n")
            f.write(f"# Application Settings\n")
            f.write(f"APP_NAME=Mastercard Chatbot\n")
            f.write(f"APP_ENV=development\n")
            f.write(f"DEBUG=True\n")
            f.write(f"\n")
            f.write(f"# Server Configuration\n")
            f.write(f"HOST=0.0.0.0\n")
            f.write(f"PORT=8000\n")
            f.write(f"\n")
            f.write(f"# Logging\n")
            f.write(f"LOG_LEVEL=INFO\n")
        
        print("✅ .env файл создан")
    
    print()
    print("🔍 Проверка подключения к PostgreSQL...")
    
    # Извлекаем имя базы данных из URL
    db_name = database_url.split('/')[-1].split('?')[0]
    
    # Подключаемся к postgres для создания новой БД если нужно
    admin_url = database_url.rsplit('/', 1)[0] + '/postgres'
    
    print(f"📊 Проверка подключения к серверу PostgreSQL...")
    if check_postgres_connection(admin_url):
        print()
        print(f"📦 Проверка наличия базы данных '{db_name}'...")
        create_database(admin_url, db_name)
        
        print()
        print(f"🔍 Проверка подключения к базе данных '{db_name}'...")
        if check_postgres_connection(database_url):
            print()
            print("=" * 60)
            print("✅ Настройка завершена успешно!")
            print("=" * 60)
            print()
            print("Следующий шаг:")
            print("  python init_database.py")
            print()
        else:
            print()
            print("⚠️  Не удалось подключиться к базе данных")
            print("   Проверьте параметры подключения в .env файле")
    else:
        print()
        print("=" * 60)
        print("❌ Не удалось подключиться к PostgreSQL")
        print("=" * 60)
        print()
        print("Возможные причины:")
        print("1. PostgreSQL не установлен")
        print("2. PostgreSQL не запущен")
        print("3. Неправильные параметры подключения")
        print("4. PostgreSQL не добавлен в PATH")
        print()
        print("Решение:")
        print("1. Установите PostgreSQL: https://www.postgresql.org/download/windows/")
        print("2. Убедитесь, что служба PostgreSQL запущена")
        print("3. Проверьте параметры подключения")
        print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Прервано пользователем")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)

