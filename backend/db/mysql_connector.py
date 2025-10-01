import mysql.connector
from mysql.connector import Error  # pyright: ignore[reportMissingImports]
from app.config import DB_CONFIG

def run_query(sql: str, params: tuple = None):
    """
    Executes a SELECT SQL on MySQL and returns dict rows.
    Use parameterized queries: placeholders are %s.
    """
    conn = None
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            port=DB_CONFIG["port"],
            charset="utf8mb4"
        )
        cur = conn.cursor(dictionary=True)  # rows as dicts
        cur.execute(sql, params or ())
        rows = cur.fetchall()
        columns = list(rows[0].keys()) if rows else []
        return {"columns": columns, "rows": rows}
    except Error as e:
        # handle/log error in your app
        return {"error": str(e)}
    finally:
        if conn:
            conn.close()
