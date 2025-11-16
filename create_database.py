"""Создание базы данных mastercard_chatbot."""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv('DATABASE_URL', '')

if not database_url:
    print("ERROR: DATABASE_URL not found in .env file")
    sys.exit(1)

print("=" * 60)
print("Setting up PostgreSQL database for Mastercard Chatbot")
print("=" * 60)

try:
    from sqlalchemy import create_engine, text
    
    # Извлекаем имя базы данных
    db_name = database_url.split('/')[-1].split('?')[0]
    
    # Подключаемся к базе postgres для создания новой БД
    admin_url = database_url.rsplit('/', 1)[0] + '/postgres'
    
    print(f"\nStep 1: Connecting to PostgreSQL server...")
    print(f"   URL: {admin_url.split('@')[1] if '@' in admin_url else admin_url}")
    
    engine = create_engine(admin_url)
    
    with engine.connect() as conn:
        # Проверяем версию
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"SUCCESS: Connected to PostgreSQL")
        print(f"   Version: {version[:60]}...")
        
        # Проверяем существование базы данных
        print(f"\nStep 2: Checking database '{db_name}'...")
        result = conn.execute(
            text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        )
        exists = result.fetchone()
        
        if exists:
            print(f"INFO: Database '{db_name}' already exists")
        else:
            print(f"Creating database '{db_name}'...")
            # Завершаем транзакцию перед CREATE DATABASE
            conn.execute(text("COMMIT"))
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            conn.commit()
            print(f"SUCCESS: Database '{db_name}' created")
        
        # Проверяем подключение к целевой базе данных
        print(f"\nStep 3: Testing connection to '{db_name}'...")
        target_engine = create_engine(database_url)
        with target_engine.connect() as target_conn:
            result = target_conn.execute(text("SELECT current_database();"))
            current_db = result.fetchone()[0]
            print(f"SUCCESS: Connected to database '{current_db}'")
            
            print("\n" + "=" * 60)
            print("SUCCESS: Database setup completed!")
            print("=" * 60)
            print("\nNext step: python init_database.py")
            
except ImportError as e:
    print(f"ERROR: Missing dependency")
    print("Install: pip install sqlalchemy psycopg2-binary python-dotenv")
    sys.exit(1)
except Exception as e:
    error_msg = str(e)
    print(f"\nERROR: Connection failed")
    print(f"   {error_msg[:150]}")
    print("\nPossible issues:")
    print("1. Wrong password in .env file")
    print("2. PostgreSQL service is not running")
    print("3. Wrong host/port in DATABASE_URL")
    print("\nCheck your .env file:")
    print(f"   DATABASE_URL format: postgresql://username:password@host:port/database")
    print(f"   Current: {database_url.split('@')[1] if '@' in database_url else database_url}")
    print("\nTo fix:")
    print("1. Edit .env file and check DATABASE_URL")
    print("2. Make sure PostgreSQL service is running:")
    print("   Get-Service | Where-Object {$_.Name -like '*postgres*'}")
    sys.exit(1)

