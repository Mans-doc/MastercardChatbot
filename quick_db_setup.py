"""Быстрая настройка базы данных."""
import os
from dotenv import load_dotenv

load_dotenv()

# Получаем DATABASE_URL
database_url = os.getenv('DATABASE_URL', 'postgresql://postgres:postgres@localhost:5432/mastercard_chatbot')

print("=" * 60)
print("PostgreSQL Database Setup")
print("=" * 60)
print()
print(f"Database URL: {database_url.split('@')[1] if '@' in database_url else database_url}")
print()

# Парсим URL
try:
    from urllib.parse import urlparse
    parsed = urlparse(database_url)
    username = parsed.username
    password = parsed.password
    host = parsed.hostname
    port = parsed.port or 5432
    db_name = parsed.path.lstrip('/').split('?')[0] or 'mastercard_chatbot'
    
    print(f"Host: {host}:{port}")
    print(f"Username: {username}")
    print(f"Database: {db_name}")
    print()
except Exception as e:
    print(f"Error parsing DATABASE_URL: {e}")
    sys.exit(1)

# Пробуем подключиться
print("Attempting connection...")

try:
    from sqlalchemy import create_engine, text, exc
    import sys
    
    # Создаем URL для подключения к базе postgres
    admin_url = f"postgresql://{username}:{password}@{host}:{port}/postgres"
    
    engine = create_engine(admin_url, echo=False)
    
    with engine.connect() as conn:
        # Проверяем версию
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"✓ Connected to PostgreSQL")
        print(f"  Version: {version.split(',')[0]}")
        
        # Проверяем/создаем базу данных
        result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
        exists = result.fetchone()
        
        if exists:
            print(f"✓ Database '{db_name}' already exists")
        else:
            print(f"Creating database '{db_name}'...")
            conn.execute(text("COMMIT"))
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            conn.commit()
            print(f"✓ Database '{db_name}' created successfully")
        
        # Проверяем подключение к целевой базе
        target_url = f"postgresql://{username}:{password}@{host}:{port}/{db_name}"
        target_engine = create_engine(target_url, echo=False)
        
        with target_engine.connect() as target_conn:
            result = target_conn.execute(text("SELECT current_database();"))
            current_db = result.fetchone()[0]
            print(f"✓ Connected to database '{current_db}'")
            
            print()
            print("=" * 60)
            print("SUCCESS: Database is ready!")
            print("=" * 60)
            print()
            print("Next step: python init_database.py")
            
except exc.OperationalError as e:
    error_code = e.orig.pgcode if hasattr(e, 'orig') and hasattr(e.orig, 'pgcode') else None
    
    if error_code == '28P01':  # Invalid password
        print()
        print("ERROR: Authentication failed - wrong password")
        print()
        print("Please check your password in .env file:")
        print(f"   DATABASE_URL=postgresql://{username}:PASSWORD@{host}:{port}/{db_name}")
        print()
        print("To fix:")
        print("1. Edit .env file")
        print("2. Replace PASSWORD with your actual PostgreSQL password")
        print("3. Run this script again")
    else:
        print()
        print("ERROR: Connection failed")
        if hasattr(e, 'orig'):
            print(f"   {str(e.orig)[:100]}")
        else:
            print(f"   {str(e)[:100]}")
        print()
        print("Possible issues:")
        print("1. Wrong password in .env file")
        print("2. PostgreSQL service is not running")
        print("3. Wrong host/port in DATABASE_URL")
        print()
        print("Check:")
        print("1. PostgreSQL service: Get-Service | Where-Object {$_.Name -like '*postgres*'}")
        print("2. .env file: DATABASE_URL should be: postgresql://username:password@host:port/database")
        
except Exception as e:
    print()
    print("ERROR: Unexpected error")
    error_str = str(e)
    print(f"   {error_str[:150]}")
    print()
    print("Check:")
    print("1. PostgreSQL is installed and running")
    print("2. .env file has correct DATABASE_URL")
    print("3. All dependencies installed: pip install -r requirements.txt")

