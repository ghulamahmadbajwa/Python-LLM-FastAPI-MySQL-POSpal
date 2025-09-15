from app.config import client
from app.schema import SCHEMA

def generate_sql(question: str) -> str:
    """Convert natural language question → SQL using LLM"""
    prompt = f"""
    You are an assistant that converts natural language questions into SQL queries.
    The database schema is as follows:

    {SCHEMA}

    Rules:
    - Use only the tables and columns listed above.
    - Follow relationships when joins are required.
    - Do not use system tables like sysdiagrams.
    - Return only SQL code, no explanations.
    - Use fully qualified column names if needed.
    - Do not invent tables or columns.

    User question: "{question}"
    """
    response = client.chat.completions.create(
        model="openai/gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return response.choices[0].message.content.strip()
