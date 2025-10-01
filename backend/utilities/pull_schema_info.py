#!/usr/bin/env python3
# pull_schema_info.py
"""
Connect to MySQL via pymysql, pull columns + primary keys + foreign keys,
save schema as JSON and also write app/schema.py with a Python literal SCHEMA.
"""

import os
import json
from pprint import pformat

try:
    # prefer reading DB_CONFIG from your app config if present
    from app.config import DB_CONFIG
except Exception:
    # fallback to env variables
    DB_CONFIG = {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", 3306)),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASS", "user"),
        "database": os.getenv("DB_NAME", "devpos_db"),
    }

import pymysql

def build_schema():
    conn = pymysql.connect(
        host=DB_CONFIG["host"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
        port=DB_CONFIG["port"],
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )

    try:
        cur = conn.cursor()
        # 1) Columns + types + COLUMN_KEY (PK/UNI/MUL)
        cur.execute("""
            SELECT TABLE_NAME, COLUMN_NAME, COLUMN_TYPE, DATA_TYPE, IS_NULLABLE, COLUMN_KEY, ORDINAL_POSITION
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = %s
            ORDER BY TABLE_NAME, ORDINAL_POSITION
        """, (DB_CONFIG["database"],))
        cols = cur.fetchall()

        # 2) Foreign keys via KEY_COLUMN_USAGE (REFERENCED_* not null)
        cur.execute("""
            SELECT TABLE_NAME, COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME, CONSTRAINT_NAME
            FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE
            WHERE TABLE_SCHEMA = %s
              AND REFERENCED_TABLE_NAME IS NOT NULL
        """, (DB_CONFIG["database"],))
        fks = cur.fetchall()

        schema = {}
        for r in cols:
            t = r["TABLE_NAME"]
            lt = t.lower()
            schema.setdefault(lt, {"table_name": t, "columns": [], "primary_keys": [], "foreign_keys": []})
            schema[lt]["columns"].append({
                "name": r["COLUMN_NAME"],
                "column_type": r["COLUMN_TYPE"],
                "data_type": r["DATA_TYPE"],
                "is_nullable": r["IS_NULLABLE"],
                "column_key": r["COLUMN_KEY"],   # 'PRI','UNI','MUL' or ''
                "ordinal_position": r["ORDINAL_POSITION"]
            })
            if r["COLUMN_KEY"] == "PRI":
                if r["COLUMN_NAME"] not in schema[lt]["primary_keys"]:
                    schema[lt]["primary_keys"].append(r["COLUMN_NAME"])

        for r in fks:
            lt = r["TABLE_NAME"].lower()
            schema.setdefault(lt, {"table_name": r["TABLE_NAME"], "columns": [], "primary_keys": [], "foreign_keys": []})
            schema[lt]["foreign_keys"].append({
                "column": r["COLUMN_NAME"],
                "ref_table": r["REFERENCED_TABLE_NAME"],
                "ref_column": r["REFERENCED_COLUMN_NAME"],
                "constraint_name": r["CONSTRAINT_NAME"]
            })

        return schema

    finally:
        try:
            cur.close()
        except:
            pass
        conn.close()


def save_outputs(schema: dict, out_json: str = "schema_from_db.json", out_py: str = "app/schema.py"):
    # ensure app folder exists
    app_dir = os.path.dirname(out_py)
    if app_dir and not os.path.exists(app_dir):
        os.makedirs(app_dir, exist_ok=True)

    # 1) save JSON copy
    with open(out_json, "w", encoding="utf-8") as jf:
        json.dump(schema, jf, indent=2, ensure_ascii=False)

    # 2) save Python file with a Python literal for easy import
    with open(out_py, "w", encoding="utf-8") as pf:
        pf.write("# Auto-generated schema file (do not edit manually)\n")
        pf.write("SCHEMA = ")
        pf.write(pformat(schema, width=120))
        pf.write("\n")

    print(f"Saved JSON schema -> {out_json}")
    print(f"Saved Python schema -> {out_py}")


if __name__ == "__main__":
    s = build_schema()
    save_outputs(s)
    print(f"Done. Tables found: {len(s)}")
