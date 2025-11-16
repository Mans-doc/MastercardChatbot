"""Проверка и настройка базы данных PostgreSQL."""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("PostgreSQL Database Setup Check")
print("=" * 60)
print()

database_url = os.getenv('DATABASE_URL', '')

if not database_url:
    print("ERROR: DATABASE_URL not found in .env file")
    print()
    print("Please create .env file with:")
    print("  DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/mastercard_chatbot")
    sys.exit(1)

# Маскируем пароль для вывода
masked_url = database_url
if '@' in database_url:
    parts = database_url.split('@')
    if '://' in parts[0]:
        user_pass = parts[0].split('://')[1]
        if ':' in user_pass:
            user, _ = user_pass.split(':', 1)
            masked_url = database_url.replace(user_pass, f"{user}:***")

print(f"Current DATABASE_URL: {masked_url}")
print()
print("Attempting connection...")
print()

try:
    from sqlalchemy import create_engine, text, exc
    
    # Парсим URL
    if '://' not in database_url:
        print("ERROR: Invalid DATABASE_URL format")
        print("Format should be: postgresql://username:password@host:port/database")
        sys.exit(1)
    
    parts = database_url.split('://')[1]
    if '@' not in parts:
        print("ERROR: Invalid DATABASE_URL format - missing @")
        sys.exit(1)
    
    user_pass, host_db = parts.split('@', 1)
    if ':' not in user_pass:
        print("ERROR: Invalid DATABASE_URL format - missing password")
        sys.exit(1)
    
    username, password = user_pass.split(':', 1)
    if '/' in host_db:
        host_port, db_name = host_db.split('/', 1)
        db_name = db_name.split('?')[0]
    else:
        print("ERROR: Invalid DATABASE_URL format - missing database name")
        sys.exit(1)
    
    if ':' in host_port:
        host, port = host_port.split(':')
    else:
        host = host_port
        port = '5432'
    
    print(f"Host: {host}:{port}")
    print(f"Username: {username}")
    print(f"Database: {db_name}")
    print()
    
    # Подключаемся к базе postgres для создания новой БД
    admin_url = f"postgresql://{username}:{password}@{host}:{port}/postgres"
    engine = create_engine(admin_url, echo=False, connect_args={'connect_timeout': 5})
    
    print("Step 1: Connecting to PostgreSQL server...")
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"  ✓ Connected to PostgreSQL")
        print(f"    Version: {version.split(',')[0][:50]}...")
        
        # Проверяем/создаем базу данных
        print(f"\nStep 2: Checking database '{db_name}'...")
        result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
        exists = result.fetchone()
        
        if exists:
            print(f"  ✓ Database '{db_name}' already exists")
        else:
            print(f"  Creating database '{db_name}'...")
            conn.execute(text("COMMIT"))
            conn.execute(text(f"CREATE DATABASE {db_name}"))
            conn.commit()
            print(f"  ✓ Database '{db_name}' created successfully")
        
        # Проверяем подключение к целевой базе
        print(f"\nStep 3: Testing connection to '{db_name}'...")
        target_engine = create_engine(database_url, echo=False, connect_args={'connect_timeout': 5})
        
        with target_engine.connect() as target_conn:
            result = target_conn.execute(text("SELECT current_database();"))
            current_db = result.fetchone()[0]
            print(f"  ✓ Connected to database '{current_db}'")
            
            print()
            print("=" * 60)
            print("SUCCESS: Database is ready!")
            print("=" * 60)
            print()
            print("Next step: python init_database.py")
            print()
            
except exc.OperationalError as e:
    error_str = str(e.orig) if hasattr(e, 'orig') else str(e)
    
    print()
    print("=" * 60)
    print("ERROR: Connection failed")
    print("=" * 60)
    print()
    
    if 'password authentication failed' in error_str.lower() or '28P01' in str(e.orig.pgcode) if hasattr(e, 'orig') and hasattr(e.orig, 'pgcode') else '':
        print("Problem: Wrong password!")
        print()
        print("Solution:")
        print("1. Open .env file in editor")
        print("2. Find DATABASE_URL line")
        print(f"3. Replace password (currently: {password[:3]}***) with your actual PostgreSQL password")
        print()
        print("Format:")
        print(f"   DATABASE_URL=postgresql://{username}:YOUR_PASSWORD@{host}:{port}/{db_name}")
        print()
        print("How to find/change PostgreSQL password:")
        print("1. Open pgAdmin 4")
        print("2. Connect to server (you'll see saved password or be prompted)")
        print("3. Or reset password in psql:")
        print(f"   psql -U {username}")
        print(f"   ALTER USER {username} PASSWORD 'new_password';")
    elif 'connection' in error_str.lower() or 'could not connect' in error_str.lower():
        print("Problem: Cannot connect to PostgreSQL server")
        print()
        print("Possible issues:")
        print("1. PostgreSQL service is not running")
        print("2. Wrong host or port")
        print()
        print("Check PostgreSQL service:")
        print("  Get-Service | Where-Object {$_.Name -like '*postgres*'}")
        print()
        print("Start service if stopped:")
        print("  Start-Service postgresql-x64-18")
    else:
        print(f"Error details: {error_str[:150]}")
        print()
        print("Possible issues:")
        print("1. Wrong password in .env file")
        print("2. PostgreSQL service is not running")
        print("3. Wrong host/port in DATABASE_URL")
        print()
        print("Check:")
        print("1. .env file: DATABASE_URL should be: postgresql://username:password@host:port/database")
        print("2. PostgreSQL service: Get-Service | Where-Object {$_.Name -like '*postgres*'}")
    
    print()
    sys.exit(1)
    
except ImportError as e:
    print()
    print("ERROR: Missing dependencies")
    print()
    print("Install required packages:")
    print("  pip install sqlalchemy psycopg2-binary python-dotenv")
    print()
    sys.exit(1)
    
except Exception as e:
    error_str = str(e)
    print()
    print("=" * 60)
    print("ERROR: Unexpected error")
    print("=" * 60)
    print()
    print(f"Error: {error_str[:150]}")
    print()
    print("Please check:")
    print("1. PostgreSQL is installed and running")
    print("2. .env file has correct DATABASE_URL")
    print("3. All dependencies installed: pip install -r requirements.txt")
    print()
    print("For help, see: НАСТРОЙКА_БД.md")
    print()
    sys.exit(1)

