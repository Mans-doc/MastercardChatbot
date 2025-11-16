"""Простой скрипт для проверки подключения к PostgreSQL."""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv('DATABASE_URL', '')

if not database_url:
    print("ERROR: DATABASE_URL not found in .env file")
    sys.exit(1)

print(f"Testing connection to: {database_url.split('@')[1] if '@' in database_url else database_url}")

try:
    from sqlalchemy import create_engine, text
    
    # Сначала проверим подключение к серверу через базу postgres
    admin_url = database_url.rsplit('/', 1)[0] + '/postgres'
    print(f"\nStep 1: Connecting to PostgreSQL server...")
    engine = create_engine(admin_url)
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"SUCCESS: Connected to PostgreSQL server")
        print(f"Version: {version[:50]}...")
        
        # Проверим существование базы данных
        db_name = database_url.split('/')[-1].split('?')[0]
        result = conn.execute(
            text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        )
        exists = result.fetchone()
        
        if exists:
            print(f"\nStep 2: Database '{db_name}' exists")
        else:
            print(f"\nStep 2: Database '{db_name}' does not exist")
            print(f"Creating database '{db_name}'...")
            conn.execute(text("COMMIT"))
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            conn.commit()
            print(f"SUCCESS: Database '{db_name}' created")
        
        # Проверим подключение к целевой базе данных
        print(f"\nStep 3: Connecting to database '{db_name}'...")
        target_engine = create_engine(database_url)
        with target_engine.connect() as target_conn:
            result = target_conn.execute(text("SELECT current_database();"))
            current_db = result.fetchone()[0]
            print(f"SUCCESS: Connected to database '{current_db}'")
            print("\n" + "="*60)
            print("All checks passed! Database is ready.")
            print("="*60)
            print("\nNext step: python init_database.py")
            
except ImportError as e:
    print(f"ERROR: Missing dependency: {e}")
    print("Run: pip install sqlalchemy psycopg2-binary python-dotenv")
    sys.exit(1)
except Exception as e:
    error_msg = str(e)
    print(f"ERROR: {error_msg[:100]}")
    print("\nPossible issues:")
    print("1. PostgreSQL is not installed")
    print("2. PostgreSQL service is not running")
    print("3. Wrong credentials in .env file")
    print("4. PostgreSQL is not accessible on localhost:5432")
    print("\nSolution:")
    print("1. Install PostgreSQL: https://www.postgresql.org/download/windows/")
    print("2. Start PostgreSQL service")
    print("3. Check DATABASE_URL in .env file")
    print("\nCurrent DATABASE_URL format:")
    print(f"   postgresql://username:password@host:port/database")
    print(f"   Example: postgresql://postgres:mypassword@localhost:5432/mastercard_chatbot")
    sys.exit(1)

