import traceback
import pymysql
from config import DB_CONFIG


def clean_sql(sql: str) -> str:
    """
    Remove Markdown code fences and extra formatting
    like ```sql ... ``` that some LLMs add.
    """
    return (
        sql.replace("```sql", "")
           .replace("```", "")
           .strip()
           .strip(";") + ";"   # ensure single ending semicolon
    )


def run_query(sql: str):
    print("🔹 [run_query] Starting execution...")
    try:
        # Clean the SQL first
        sql = clean_sql(sql)
        print("🔹 [run_query] Cleaned SQL:", sql)

        print("🔹 [run_query] Connecting to DB...")
        conn = pymysql.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            port=DB_CONFIG["port"],
            connect_timeout=5,
            cursorclass=pymysql.cursors.DictCursor,
        )
        print("🔹 [run_query] Connection established")
        cursor = conn.cursor()

        print("🔹 [run_query] Executing SQL:", sql)
        cursor.execute(sql)
        print("🔹 [run_query] SQL executed successfully")

        rows = cursor.fetchall()
        print("✅ [run_query] Rows fetched:", len(rows))

        cursor.close()
        conn.close()
        return {"rows": rows}

    except pymysql.MySQLError as e:
        print("❌ [run_query] MySQL Error:", str(e))
        traceback.print_exc()
        return {"error": str(e), "sql": sql, "trace": traceback.format_exc()}
    except Exception as e:
        print("❌ [run_query] Unexpected error:", str(e))
        traceback.print_exc()
        return {"error": str(e), "sql": sql, "trace": traceback.format_exc()}
    finally:
        print("🔹 [run_query] Cleanup completed")
