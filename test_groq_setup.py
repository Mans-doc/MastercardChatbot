"""Test script to check Groq setup."""
import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

print("=== Groq Setup Test ===\n")

# Check environment variables
groq_key = os.getenv('GROQ_API_KEY') or os.getenv('groq_api_key')
llm_provider = os.getenv('LLM_PROVIDER') or os.getenv('llm_provider', 'groq')

print(f"GROQ_API_KEY: {'SET' if groq_key else 'NOT SET'}")
if groq_key:
    print(f"  Key starts with: {groq_key[:10]}...")
print(f"LLM_PROVIDER: {llm_provider}\n")

# Try to load config
try:
    from config import settings
    print(f"Config GROQ_API_KEY: {'SET' if settings.groq_api_key else 'NOT SET'}")
    print(f"Config LLM_PROVIDER: {settings.llm_provider}\n")
except Exception as e:
    print(f"Config error: {e}\n")

# Try to import langchain-groq
try:
    from langchain_groq import ChatGroq
    print("OK: langchain-groq imported successfully")
except ImportError as e:
    print(f"ERROR: langchain-groq import error: {e}")
    print("   Run: pip install langchain-groq groq\n")

# Try to initialize LLM
try:
    from nlp_engine import NLPEngine
    nlp = NLPEngine()
    print(f"LLM initialized: {'YES' if nlp.llm else 'NO'}")
    if nlp.llm:
        print(f"LLM type: {type(nlp.llm).__name__}")
    else:
        print("   Reason: No API key configured or initialization failed")
except Exception as e:
    print(f"ERROR: NLP Engine error: {e}\n")

print("\n=== Test Complete ===")

