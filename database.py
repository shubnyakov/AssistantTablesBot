import sqlite3

DB_PATH = "database.db"


def create_table(table: str, columns: list[str]) -> dict:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cols_sql = ", ".join(f"{col} TEXT" for col in columns)
    cursor.execute(
        f"CREATE TABLE IF NOT EXISTS {table} ("
        f"id INTEGER PRIMARY KEY AUTOINCREMENT, {cols_sql})",
    )
    conn.commit()

    cursor.execute(f"PRAGMA table_info({table})")
    table_info = cursor.fetchall()

    conn.close()

    return {
        "columns": [col[1] for col in table_info],
        "col_count": len(table_info),
    }
