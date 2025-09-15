from fastapi import APIRouter, Query
from tabulate import tabulate
from app.sql_generator import generate_sql
from app.db import run_query
from app.humanizer import generate_human_answer
from app.config import DB_CONFIG
import pyodbc, os

router = APIRouter()

@router.get("/")
def root():
    return {"message": "✅ SQL Chatbot API is running! Try /ask?question=Show me all passengers"}

@router.get("/ask")
def ask(question: str = Query(..., description="Your natural language question")):
    """Main endpoint: NL question → SQL → DB results → human-friendly answer."""
    sql = generate_sql(question)
    results = run_query(sql)

    pretty_table = (
        tabulate(results["rows"], headers="keys", tablefmt="grid")
        if results["rows"]
        else "No results found."
    )

    human_answer = generate_human_answer(question, results)

    return {
        "sql": sql,
        "results": results,
        "pretty": pretty_table,
        "human": human_answer
    }

@router.get("/health")
def health_check():
    """Health check for API + DB connection."""
    try:
        conn_str = (
            f"DRIVER={{{DB_CONFIG['driver']}}};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"Trusted_Connection={DB_CONFIG['trusted_connection']};"
        )
        conn = pyodbc.connect(conn_str)
        conn.close()
        return {
            "status": "healthy",
            "database": "connected",
            "openrouter": "configured" if os.getenv("OPENROUTER_API_KEY") else "not_configured",
        }
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
