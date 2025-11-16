"""Check .env file contents."""
import os
from pathlib import Path

print("=== .env File Check ===\n")

env_file = Path(".env")

if not env_file.exists():
    print("ERROR: .env file not found!")
    exit(1)

print(f"File exists: {env_file.absolute()}\n")
print("File contents:")
print("-" * 50)

with open(env_file, 'r', encoding='utf-8') as f:
    lines = f.readlines()
    for i, line in enumerate(lines, 1):
        # Don't print full API keys, just show structure
        if 'GROQ' in line.upper() or 'API' in line.upper():
            if '=' in line:
                parts = line.split('=', 1)
                key = parts[0].strip()
                value = parts[1].strip() if len(parts) > 1 else ""
                if value:
                    # Show first 10 chars of value
                    masked = value[:10] + "..." if len(value) > 10 else value
                    print(f"Line {i}: {key} = {masked}")
                else:
                    print(f"Line {i}: {key} = (EMPTY)")
            else:
                print(f"Line {i}: {line.rstrip()} (NO = SIGN)")
        else:
            # Show other lines too
            print(f"Line {i}: {line.rstrip()}")

print("-" * 50)
print("\nChecking variable names:")
print(f"  GROQ_API_KEY: {'FOUND' if 'GROQ_API_KEY' in ''.join(lines).upper() else 'NOT FOUND'}")
print(f"  groq_api_key: {'FOUND' if 'groq_api_key' in ''.join(lines).lower() else 'NOT FOUND'}")
print(f"  Any GROQ: {'FOUND' if 'GROQ' in ''.join(lines).upper() else 'NOT FOUND'}")

print("\nTesting load:")
from dotenv import load_dotenv
load_dotenv()

groq_key = os.getenv('GROQ_API_KEY') or os.getenv('groq_api_key')
print(f"  Loaded: {'YES' if groq_key else 'NO'}")
if groq_key:
    print(f"  Key starts with: {groq_key[:10]}...")

