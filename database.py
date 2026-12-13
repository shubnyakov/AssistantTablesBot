import os
import re
import sqlite3

DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "bot.db")

def create_table(table_name: str, columns: list[str]) -> dict:
    cols_sql = ", ".join(f"{col} TEXT" for col in columns)
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            f'CREATE TABLE IF NOT EXISTS "{table_name}" ('
            f"id INTEGER PRIMARY KEY AUTOINCREMENT, {cols_sql})",
        )
        table_info = db.execute(f'PRAGMA table_info("{table_name}")').fetchall()

    user_columns = [col[1] for col in table_info if col[5] == 0]
    return {
        "columns": user_columns,
        "col_count": len(user_columns),  # было len(table_info)
    }


def get_table_info(table_name: str) -> dict | None:
    with sqlite3.connect(DB_PATH) as db:
        cols = db.execute(f'PRAGMA table_info("{table_name}")').fetchall()

    if not cols:
        return None

    pk = [c[1] for c in cols if c[5] != 0]
    return {
        "columns": [c[1] for c in cols if c[5] == 0],  # без id
        "pk": pk[0] if pk else "rowid",
    }


def add_record(table_name: str, columns: list[str], values: list) -> None:
    cols_sql = ", ".join(f'"{c}"' for c in columns)
    placeholders = ", ".join("?" for _ in columns)

    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            f'INSERT INTO "{table_name}" ({cols_sql}) VALUES ({placeholders})',
            values,
        )


def get_records(table_name: str) -> list[sqlite3.Row]:
    with sqlite3.connect(DB_PATH) as db:
        db.row_factory = sqlite3.Row
        return db.execute(f'SELECT * FROM "{table_name}"').fetchall()


def delete_record(table_name: str, row_id: int) -> None:
    with sqlite3.connect(DB_PATH) as db:
        db.execute(f'DELETE FROM "{table_name}" WHERE rowid = ?', (row_id,))


def update_record(table_name: str, row_id: int, column: str, value: str) -> None:
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            f'UPDATE "{table_name}" SET "{column}" = ? WHERE rowid = ?',
            (value, row_id),
        )


def list_tables() -> list[str]:
    with sqlite3.connect(DB_PATH) as db:
        rows = db.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'",
        ).fetchall()
    return [r[0] for r in rows]


def sanitize_name(raw: str) -> str:
    name = raw.strip().lower().replace(" ", "_")
    return name if re.fullmatch(r"[a-zа-яё0-9_]+", name) else ""


def table_exists(table_name: str) -> bool:
    with sqlite3.connect(DB_PATH) as db:
        row = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            (table_name,),
        ).fetchone()
    return row is not None
