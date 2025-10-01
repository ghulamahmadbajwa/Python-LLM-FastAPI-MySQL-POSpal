from config.config import client
from schema.schema_loader import get_relevant_schema, schema_to_prompt
import traceback


def generate_sql(question: str) -> str:
    """Convert natural language question → SQL using LLM"""

    print("\n🟢 [generate_sql] Called with question:", question)

    # ✅ Get relevant schema subset
    schema_subset = get_relevant_schema(question)
    schema_text = schema_to_prompt(schema_subset)

    # Build the LLM prompt
    prompt = f"""
    You are an expert SQL query generator.
    Your task: Convert natural language into **valid MySQL SQL queries**.

    The database schema (relevant subset) is below:

    {schema_text}

    ### STRICT RULES ###
    - Use only the tables and columns listed above.
    - Treat (PK) as a primary key and (FK) as a foreign key.
    - Use JOINs only when FK → PK relationships exist.
    - Never invent new tables, columns, or relationships.
    - Output only the SQL query (no explanation, no comments).
    - Always add LIMIT 20 unless the question explicitly asks for all rows.

    ### User Question ###
    "{question}"

    ### Final Answer ###
    SQL_QUERY:
    """

    try:
        print("🟡 [generate_sql] Sending prompt to LLM...")
        response = client.chat.completions.create(
            model="deepseek/deepseek-chat-v3.1:free",  # 🔄 better than gpt-3.5-turbo
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=512,
        )
        print("✅ [generate_sql] Response received")

        sql = response.choices[0].message.content.strip()

        # Ensure only SQL is returned
        if sql.startswith("SQL_QUERY:"):
            sql = sql.replace("SQL_QUERY:", "").strip()

        print("🔹 [generate_sql] Generated SQL:", sql)

        # ✅ Token usage logging
        if hasattr(response, "usage") and response.usage:
            print(f"🔹 Tokens → prompt: {response.usage.prompt_tokens}, "
                  f"completion: {response.usage.completion_tokens}, "
                  f"total: {response.usage.total_tokens}")

        return sql

    except Exception as e:
        print("❌ [generate_sql] ERROR")
        traceback.print_exc()
        return f"-- ERROR: {str(e)}"
