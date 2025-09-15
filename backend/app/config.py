import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# OpenRouter client
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# Database configuration
DB_CONFIG = {
    "server": os.getenv("DB_SERVER", "DEXTER"),
    "database": os.getenv("DB_NAME", "Airline"),
    "driver": os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server"),
    "trusted_connection": os.getenv("DB_TRUSTED_CONNECTION", "yes"),
}
