from fastapi import APIRouter, Query
from tabulate import tabulate
from schema.sql_generator import generate_sql
from db.db import run_query
from db.humanizer import generate_human_answer
from config import DB_CONFIG
from schema.schema_loader import get_relevant_schema, schema_to_prompt
import pymysql, os, traceback

router = APIRouter()

# ---------------------------
# Root
# ---------------------------
@router.get("/")
def root():
    return {"message": "✅ SQL Chatbot API is running! Try /ask?question=Show me all passengers"}


# ---------------------------
# Main Q&A endpoint
# ---------------------------
@router.get("/ask")
def ask(question: str = Query(...)):
    print("\n🟢 Incoming request: /ask")
    print("🔹 User question:", question)

    try:
        print("🟡 Calling generate_sql() ...")
        sql = generate_sql(question)
        print("✅ SQL generated:", sql)

        print("🟡 Running SQL query...")
        results = run_query(sql)
        print("✅ Query executed. Results object:", results)

        pretty_table = (
            tabulate(results["rows"], headers="keys", tablefmt="grid")
            if results.get("rows") else "No results found."
        )
        print("🟡 Pretty table prepared")

        print("🟡 Calling generate_human_answer() ...")
        human_answer = generate_human_answer(question, results)
        print("✅ Human answer generated:", human_answer)

        return {
            "sql": sql,
            "results": results,
            "pretty": pretty_table,
            "human": human_answer
        }
    except Exception as e:
        print("❌ ERROR in /ask endpoint")
        print("🔻 SQL was:", locals().get("sql", None))
        print("🔻 Results so far:", locals().get("results", None))
        traceback.print_exc()
        return {"error": str(e), "trace": traceback.format_exc()}


# ---------------------------
# Health check endpoint
# ---------------------------
@router.get("/health")
def health_check():
    """Health check for API + DB connection."""
    print("\n🟢 Health check called")
    try:
        print("🔹 [health] Attempting DB connection with config:", DB_CONFIG)
        conn = pymysql.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            port=DB_CONFIG["port"],
            connect_timeout=5
        )
        print("🔹 [health] Connection established")
        conn.close()
        print("✅ DB connection successful")
        return {
            "status": "healthy",
            "database": "connected",
            "openrouter": "configured" if os.getenv("OPENROUTER_API_KEY") else "not_configured",
        }
    except pymysql.MySQLError as e:
        print("❌ [health] MySQL Error:", str(e))
        traceback.print_exc()
        return {"status": "unhealthy", "error": str(e)}
    except Exception as e:
        print("❌ [health] Unexpected error:", str(e))
        traceback.print_exc()
        return {"status": "unhealthy", "error": str(e)}


# ---------------------------
# Schema Debug endpoint
# ---------------------------
@router.get("/schema/relevant")
def schema_relevant(question: str = Query(..., description="User natural language question")):
    """Debug endpoint: Show which schema subset will be sent to the LLM"""
    schema_subset = get_relevant_schema(question)
    schema_text = schema_to_prompt(schema_subset)

    return {
        "question": question,
        "relevant_tables": list(schema_subset.keys()),
        "schema_text": schema_text,
    }
