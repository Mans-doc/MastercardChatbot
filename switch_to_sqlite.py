"""Переключение на SQLite."""
import os

env_content = """# Database Configuration (SQLite - no setup required)
DATABASE_URL=sqlite:///./mastercard_chatbot.db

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

# Создаем .env файл
with open('.env', 'w', encoding='utf-8') as f:
    f.write(env_content)

print("=" * 60)
print("SQLite Configuration Setup")
print("=" * 60)
print()
print("✓ .env file updated to use SQLite")
print()
print("DATABASE_URL changed to: sqlite:///./mastercard_chatbot.db")
print()
print("Next step: python init_database.py")
print()

