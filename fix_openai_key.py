"""Helper to check and fix OpenAI API key in .env"""
import os
from pathlib import Path
from dotenv import load_dotenv

print("=== OpenAI API Key Check ===\n")

env_file = Path(".env")

if not env_file.exists():
    print("ERROR: .env file not found!")
    exit(1)

# Load .env
load_dotenv()

# Check key
key = os.getenv('OPENAI_API_KEY') or os.getenv('openai_api_key')
provider = os.getenv('LLM_PROVIDER') or os.getenv('llm_provider', 'groq')

print(f"OPENAI_API_KEY found: {'YES' if key else 'NO'}")
if key:
    print(f"  Key length: {len(key)}")
    print(f"  Key starts with: {key[:10]}...")
    print(f"  Key ends with: ...{key[-4:]}")
    
    # Validate format
    if key.startswith('sk-'):
        print("  Format: OK (starts with sk-)")
    elif key.startswith('sk-proj-'):
        print("  Format: OK (starts with sk-proj-)")
    else:
        print("  Format: WARNING (should start with sk- or sk-proj-)")
    
    # Check for common issues
    if ' ' in key:
        print("  ERROR: Key contains spaces!")
    if 'your_' in key.lower():
        print("  ERROR: Key appears to be placeholder!")
    
else:
    print("  ERROR: Key not found in .env file!")
    print("\nTo fix:")
    print("1. Open .env file")
    print("2. Add line: OPENAI_API_KEY=sk-your_key_here")
    print("3. Replace 'sk-your_key_here' with your actual key")
    print("4. NO spaces around = sign")

print(f"\nLLM_PROVIDER: {provider}")

# Test config load
try:
    from config import settings
    config_key = settings.openai_api_key
    print(f"\nConfig OPENAI_API_KEY: {'YES' if config_key else 'NO'}")
    if config_key:
        print(f"  Key matches: {'YES' if config_key == key else 'NO'}")
except Exception as e:
    print(f"\nConfig error: {e}")

print("\n=== Common Issues ===")
print("1. Key has spaces around = sign")
print("   WRONG: OPENAI_API_KEY = sk-xxx")
print("   RIGHT: OPENAI_API_KEY=sk-xxx")
print("\n2. Key is placeholder")
print("   Make sure you replaced 'sk-your_key_here' with real key")
print("\n3. Key copied incorrectly")
print("   Check that full key was copied (usually ~50+ characters)")
print("\n4. Wrong key type")
print("   Make sure you're using API key, not organization ID")
print("\n5. Key expired or invalid")
print("   Check your OpenAI account dashboard")

