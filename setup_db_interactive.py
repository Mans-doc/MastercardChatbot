"""Интерактивная настройка базы данных PostgreSQL."""
import os
from dotenv import load_dotenv

load_dotenv()

print("=" * 60)
print("PostgreSQL Database Setup - Interactive")
print("=" * 60)
print()

# Получаем текущий DATABASE_URL
current_url = os.getenv('DATABASE_URL', '')

if current_url:
    print(f"Current DATABASE_URL from .env:")
    # Маскируем пароль
    masked_url = current_url
    if '@' in current_url:
        parts = current_url.split('@')
        user_pass = parts[0].split('://')[1]
        if ':' in user_pass:
            user, _ = user_pass.split(':', 1)
            masked_url = current_url.replace(user_pass, f"{user}:***")
    print(f"  {masked_url}")
    print()

print("Enter PostgreSQL connection details:")
print("(Press Enter to use defaults from .env)")
print()

host = input("Host [localhost]: ").strip() or "localhost"
port = input("Port [5432]: ").strip() or "5432"
username = input("Username [postgres]: ").strip() or "postgres"
password = input("Password (will be saved to .env): ").strip()
db_name = input("Database name [mastercard_chatbot]: ").strip() or "mastercard_chatbot"

if not password:
    print("\nERROR: Password is required!")
    print("\nIf you forgot your PostgreSQL password:")
    print("1. Check pgAdmin for saved password")
    print("2. Or reset password:")
    print("   ALTER USER postgres PASSWORD 'new_password';")
    exit(1)

database_url = f"postgresql://{username}:{password}@{host}:{port}/{db_name}"

print()
print("=" * 60)
print("Testing connection...")
print("=" * 60)
print()

try:
    from sqlalchemy import create_engine, text, exc
    
    # Подключаемся к базе postgres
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
        target_engine = create_engine(database_url, echo=False)
        
        with target_engine.connect() as target_conn:
            result = target_conn.execute(text("SELECT current_database();"))
            current_db = result.fetchone()[0]
            print(f"✓ Connected to database '{current_db}'")
            
            # Сохраняем в .env
            print()
            print("Saving settings to .env file...")
            
            env_content = f"""# Database Configuration
DATABASE_URL={database_url}

# OpenAI API (for NLP - optional)
OPENAI_API_KEY=your_openai_api_key_here

# Application Settings
APP_NAME=Mastercard Chatbot
APP_ENV=development
DEBUG=True

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Logging
LOG_LEVEL=INFO
"""
            
            with open('.env', 'w', encoding='utf-8') as f:
                f.write(env_content)
            
            print("✓ Settings saved to .env file")
            
            print()
            print("=" * 60)
            print("SUCCESS: Database setup completed!")
            print("=" * 60)
            print()
            print("Next step:")
            print("  python init_database.py")
            
except exc.OperationalError as e:
    error_str = str(e.orig) if hasattr(e, 'orig') else str(e)
    
    if 'password authentication failed' in error_str.lower() or '28P01' in error_str:
        print()
        print("ERROR: Authentication failed - wrong password")
        print()
        print("Please try again with correct password")
        print("Or reset password in PostgreSQL:")
        print("  psql -U postgres")
        print("  ALTER USER postgres PASSWORD 'new_password';")
    else:
        print()
        print("ERROR: Connection failed")
        print(f"   {error_str[:100]}")
        print()
        print("Possible issues:")
        print("1. PostgreSQL service is not running")
        print("2. Wrong host/port")
        print("3. Network connection issue")
        print()
        print("Check PostgreSQL service:")
        print("  Get-Service | Where-Object {$_.Name -like '*postgres*'}")
        
except Exception as e:
    print()
    print("ERROR: Unexpected error")
    print(f"   {str(e)[:150]}")
    print()
    print("Please check:")
    print("1. PostgreSQL is installed")
    print("2. PostgreSQL service is running")
    print("3. All dependencies: pip install -r requirements.txt")

