import sqlite3

DB_PATH = "database.db"


def create_table(table_name: str, columns: list[str]) -> dict:
    cols_sql = ", ".join(f"{col} TEXT" for col in columns)
    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            f'CREATE TABLE IF NOT EXISTS "{table_name}" ('
            f"id INTEGER PRIMARY KEY AUTOINCREMENT, {cols_sql})",
        )
        table_info = db.execute(f'PRAGMA table_info("{table_name}")').fetchall()

    return {
        "columns": [col[1] for col in table_info if col[5] == 0],
        "col_count": len(table_info),
    }


def get_table_info(table_name: str) -> dict | None:
    """Возвращает {'columns': [...]} или None, если таблицы нет."""
    with sqlite3.connect(DB_PATH) as db:
        cols = db.execute(f'PRAGMA table_info("{table_name}")').fetchall()

    if not cols:  # несуществующая таблица -> пустой список
        return None

    return {"columns": [c[1] for c in cols if c[5] == 0]}  # без pk (id)


def add_record(table_name: str, columns: list[str], values: list) -> None:
    cols_sql = ", ".join(f'"{c}"' for c in columns)
    placeholders = ", ".join("?" for _ in columns)

    with sqlite3.connect(DB_PATH) as db:
        db.execute(
            f'INSERT INTO "{table_name}" ({cols_sql}) VALUES ({placeholders})',
            values,
        )
