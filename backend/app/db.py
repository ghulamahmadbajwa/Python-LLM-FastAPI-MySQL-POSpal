import pyodbc
from app.config import DB_CONFIG

def run_query(sql: str):
    """Executes the SQL query on SQL Server and returns results."""
    conn_str = (
        f"DRIVER={{{DB_CONFIG['driver']}}};"
        f"SERVER={DB_CONFIG['server']};"
        f"DATABASE={DB_CONFIG['database']};"
        f"Trusted_Connection={DB_CONFIG['trusted_connection']};"
    )

    conn = pyodbc.connect(conn_str)
    cur = conn.cursor()
    cur.execute(sql)

    # Extract columns and rows
    columns = [column[0] for column in cur.description]
    rows = [dict(zip(columns, row)) for row in cur.fetchall()]

    cur.close()
    conn.close()

    return {"columns": columns, "rows": rows}
