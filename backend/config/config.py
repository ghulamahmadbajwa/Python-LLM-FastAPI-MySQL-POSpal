import os
from openai import OpenAI
from dotenv import load_dotenv


# Load environment variables
load_dotenv()
print("Environment variables loaded.")

# OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)
print("OpenAI client initialized.")
print(
    f"OpenRouter API Key loaded: {'Yes' if os.getenv('OPENROUTER_API_KEY') else 'No'}"
)

DB_CONFIG = {
    "engine": os.getenv("DB_ENGINE", "mysql"),
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("DB_PORT", 3306)),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASS", ""),
    "database": os.getenv("DB_NAME", "devpos_db"),
}

print("\nDB_CONFIG:")
print(f"  Engine: {DB_CONFIG['engine']}")
print(f"  Host: {DB_CONFIG['host']}")
print(f"  Port: {DB_CONFIG['port']}")
print(f"  User: {DB_CONFIG['user']}")
print(
    f"  Password: {'*' * len(DB_CONFIG['password']) if DB_CONFIG['password'] else 'Not set'}"
)
print(f"  Database: {DB_CONFIG['database']}")
