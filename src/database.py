"""
Модуль database.py — работа с базой данных SQLite для учёта медицинских карт.
Все SQL-запросы хранятся отдельно в файле queries.sql.
Используется только встроенная библиотека Python (sqlite3, os, datetime).
"""

import os
import sqlite3
from datetime import datetime

# Пути к корню проекта, файлу базы данных и файлу с SQL-запросами
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(SRC_DIR)
DB_NAME = os.path.join(PROJECT_DIR, "medical_cards.db")
QUERIES_FILE = os.path.join(SRC_DIR, "queries.sql")


def load_queries():
    """Читает SQL-запросы из файла queries.sql и возвращает словарь {имя: запрос}."""
    queries = {}
    current_name = None
    current_lines = []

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


# Загружаем все SQL-запросы один раз при импорте модуля
QUERIES = load_queries()


def lower_ru(text):
    """Вспомогательная функция для корректного поиска кириллицы без учёта регистра."""
    return text.lower() if isinstance(text, str) else text


def get_connection():
    """Открывает соединение с базой данных SQLite и включает поддержку внешних ключей."""
    conn = sqlite3.connect(DB_NAME)
    # Позволяет обращаться к полям записи как к словарю: row["full_name"]
    conn.row_factory = sqlite3.Row
    # Включаем проверку внешних ключей (FOREIGN KEY и ON DELETE CASCADE)
    conn.execute("PRAGMA foreign_keys = ON")
    # Переопределяем LOWER(), чтобы поиск работал для русских букв (Иванов == иванов)
    conn.create_function("LOWER", 1, lower_ru)
    return conn


def init_db():
    """Создаёт все 4 таблицы по ER-диаграмме и заполняет их тестовыми записями при первом запуске."""
    with get_connection() as conn:
        cursor = conn.cursor()

        # 1. Создаём таблицы в правильном порядке (сначала родительские, затем зависимые)
        cursor.execute(QUERIES["create_patients_table"])
        cursor.execute(QUERIES["create_medical_cards_table"])
        cursor.execute(QUERIES["create_doctors_table"])
        cursor.execute(QUERIES["create_visits_table"])

        # 2. Добавляем тестовые записи, если таблицы ещё пустые
        cursor.execute(QUERIES["count_patients"])
        if cursor.fetchone()[0] == 0:
            cursor.execute(QUERIES["seed_patients"])
            cursor.execute(QUERIES["seed_medical_cards"])

        cursor.execute(QUERIES["count_doctors"])
        if cursor.fetchone()[0] == 0:
            cursor.execute(QUERIES["seed_doctors"])

        cursor.execute(QUERIES["count_visits"])
        if cursor.fetchone()[0] == 0:
            cursor.execute(QUERIES["seed_visits"])

        conn.commit()


def get_all_patients():
    """Возвращает список всех пациентов вместе с их медицинскими картами."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(QUERIES["get_all_cards"])
        return cursor.fetchall()


def add_patient(card_number, full_name, birth_date, policy_number, diagnosis, phone):
    """
    Добавляет нового пациента и его медицинскую карту (связь 1:1) в одной транзакции.
    Возвращает кортеж (успех: bool, сообщение: str).
    """
    created_at = datetime.now().strftime("%d.%m.%Y %H:%M")
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            QUERIES["add_patient"],
            (full_name, birth_date, policy_number, phone),
        )
        patient_id = cursor.lastrowid
        cursor.execute(
            QUERIES["add_medical_card"],
            (patient_id, card_number, diagnosis, created_at),
        )
        conn.commit()
        return True, f"Медицинская карта {card_number} успешно добавлена (ID пациента: {patient_id})."
    except sqlite3.IntegrityError:
        conn.rollback()
        return False, "Ошибка: пациент с таким номером карты или полисом ОМС уже существует."
    finally:
        conn.close()


def search_patients(query):
    """Ищет пациентов по ФИО, номеру карты, полису ОМС или диагнозу."""
    pattern = f"%{query.strip()}%"
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            QUERIES["search_cards"],
            (pattern, pattern, pattern, pattern),
        )
        return cursor.fetchall()


def get_patient_by_id(patient_id):
    """Возвращает данные пациента и его медицинской карты по ID пациента или None."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(QUERIES["get_patient_by_id"], (patient_id,))
        return cursor.fetchone()


def update_patient_field(patient_id, field_name, new_value):
    """Обновляет диагноз (в medical_cards) или телефон (в patients) выбранного пациента."""
    query_map = {
        "diagnosis": "update_diagnosis",
        "phone": "update_phone",
    }
    if field_name not in query_map:
        return False, "Недопустимое поле для редактирования."

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            QUERIES[query_map[field_name]],
            (new_value, patient_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"Запись с ID {patient_id} не найдена."
        return True, f"Запись с ID {patient_id} успешно обновлена."


def delete_patient(patient_id):
    """Удаляет пациента (его карта и история приёмов удаляются автоматически через ON DELETE CASCADE)."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(QUERIES["delete_patient"], (patient_id,))
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"Запись с ID {patient_id} не найдена."
        return True, f"Пациент с ID {patient_id} и его медицинская карта удалены из базы."


def get_all_doctors():
    """Возвращает список всех врачей."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(QUERIES["get_all_doctors"])
        return cursor.fetchall()


def get_doctor_by_id(doctor_id):
    """Возвращает врача по его ID или None."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(QUERIES["get_doctor_by_id"], (doctor_id,))
        return cursor.fetchone()


def get_visits_by_patient(patient_id):
    """Возвращает историю приёмов для выбранного пациента."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(QUERIES["get_visits_by_patient"], (patient_id,))
        return cursor.fetchall()


def add_visit(patient_id, doctor_id, visit_date, notes):
    """Добавляет запись о приёме пациента у врача."""
    patient = get_patient_by_id(patient_id)
    if not patient:
        return False, f"Пациент с ID {patient_id} не найден."

    doctor = get_doctor_by_id(doctor_id)
    if not doctor:
        return False, f"Врач с ID {doctor_id} не найден."

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            QUERIES["add_visit"],
            (patient["card_id"], doctor_id, visit_date, notes),
        )
        conn.commit()
        return True, f"Приём у врача ({doctor['full_name']}) добавлен в карту {patient['card_number']}."
