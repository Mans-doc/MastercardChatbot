"""Helper script to add GROQ_API_KEY to .env file."""
import os
from pathlib import Path

print("=== Add Groq API Key to .env ===\n")

env_file = Path(".env")

if not env_file.exists():
    print("ERROR: .env file not found!")
    exit(1)

# Read current content
with open(env_file, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Check if GROQ_API_KEY already exists
has_groq = any('GROQ_API_KEY' in line.upper() for line in lines)

if has_groq:
    print("GROQ_API_KEY already exists in .env file!")
    print("\nCurrent GROQ lines:")
    for line in lines:
        if 'GROQ' in line.upper():
            print(f"  {line.rstrip()}")
else:
    print("GROQ_API_KEY not found. Adding it...\n")
    
    # Ask for API key
    print("Please enter your Groq API key (starts with gsk_):")
    print("(Or press Enter to add placeholder)")
    api_key = input("> ").strip()
    
    if not api_key:
        api_key = "gsk_your_groq_api_key_here"
        print(f"\nUsing placeholder: {api_key}")
        print("You can edit .env file later to add your real key.")
    
    # Find where to add (after database section)
    insert_index = len(lines)
    for i, line in enumerate(lines):
        if line.strip().startswith('#') and ('Database' in line or 'database' in line):
            # Find next empty line or end
            for j in range(i+1, len(lines)):
                if lines[j].strip() == '':
                    insert_index = j + 1
                    break
            break
    
    # Prepare new lines
    new_lines = []
    if insert_index < len(lines) and lines[insert_index-1].strip() != '':
        new_lines.append('\n')
    
    new_lines.append('# Groq API (Free & Fast!)\n')
    new_lines.append(f'GROQ_API_KEY={api_key}\n')
    new_lines.append('LLM_PROVIDER=groq\n')
    
    # Insert
    lines[insert_index:insert_index] = new_lines
    
    # Write back
    with open(env_file, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    
    print(f"\n✅ Added GROQ_API_KEY to .env file!")
    print(f"   Location: {env_file.absolute()}")
    print("\nNext steps:")
    print("1. If you used placeholder, edit .env and replace with your real key")
    print("2. Restart backend: python main.py")
    print("3. Test: venv\\Scripts\\python.exe test_groq_setup.py")

