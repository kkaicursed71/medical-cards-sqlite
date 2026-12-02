"""
Модуль database.py — подключение к базе данных SQLite и инициализация таблиц.
SQL-запросы хранятся в файле queries.sql.
"""

import os
import sqlite3

DB_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.dirname(DB_DIR)
PROJECT_DIR = os.path.dirname(SRC_DIR)

DB_NAME = os.path.join(PROJECT_DIR, "medical_cards.db")
QUERIES_FILE = os.path.join(DB_DIR, "queries.sql")


def load_queries() -> dict[str, str]:
    """Читает SQL-запросы из файла queries.sql и возвращает словарь {имя: запрос}."""
    queries: dict[str, str] = {}
    current_name = None
    current_lines: list[str] = []

    with open(QUERIES_FILE, "r", encoding="utf-8") as file:
        for line in file:
            stripped = line.strip()
            if stripped.startswith("-- [") and stripped.endswith("]"):
                if current_name:
                    queries[current_name] = "\n".join(current_lines).strip()
                current_name = stripped[4:-1].strip()
                current_lines = []
            elif current_name and not stripped.startswith("--"):
                current_lines.append(line.rstrip())

    if current_name:
        queries[current_name] = "\n".join(current_lines).strip()

    return queries


QUERIES = load_queries()


def lower_ru(text):
    """Вспомогательная функция для поиска кириллицы без учёта регистра."""
    return text.lower() if isinstance(text, str) else text


def get_connection() -> sqlite3.Connection:
    """Возвращает объект подключения к базе данных SQLite."""
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.create_function("LOWER", 1, lower_ru)
    return conn


def init_db():
    """Создаёт таблицы по ER-диаграмме и добавляет тестовые данные при первом запуске."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(QUERIES["create_patients_table"])
    cur.execute(QUERIES["create_medical_cards_table"])
    cur.execute(QUERIES["create_doctors_table"])
    cur.execute(QUERIES["create_visits_table"])
    cur.execute(QUERIES["create_users_table"])

    cur.execute(QUERIES["count_patients"])
    if cur.fetchone()[0] == 0:
        cur.execute(QUERIES["seed_patients"])
        cur.execute(QUERIES["seed_medical_cards"])

    cur.execute(QUERIES["count_doctors"])
    if cur.fetchone()[0] == 0:
        cur.execute(QUERIES["seed_doctors"])

    cur.execute(QUERIES["count_visits"])
    if cur.fetchone()[0] == 0:
        cur.execute(QUERIES["seed_visits"])

    cur.execute(QUERIES["count_users"])
    if cur.fetchone()[0] == 0:
        cur.execute(QUERIES["seed_users"])

    # Автоматическая миграция: перехэшируем старые незахэшированные пароли, если они есть в БД
    from services.auth_service import hash_password, is_password_hashed

    cur.execute(QUERIES["user_get_all"])
    for user_id, _login, stored_password, _role, _patient_id in cur.fetchall():
        if not is_password_hashed(stored_password):
            cur.execute(
                QUERIES["user_update_password"],
                (hash_password(stored_password), user_id),
            )

    conn.commit()
    conn.close()


def fetch_table_as_dicts(table_name: str) -> list[dict]:
    """
    Универсально извлекает все записи указанной таблицы БД в виде списка словарей.
    Имя таблицы проверяется по системному каталогу sqlite_master.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
        (table_name,),
    )
    if not cur.fetchone():
        conn.close()
        raise ValueError(f"Таблица «{table_name}» не существует в базе данных.")

    cur.execute(f"SELECT * FROM {table_name}")
    columns = [col[0] for col in cur.description]
    rows = cur.fetchall()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]
