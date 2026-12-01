"""Репозиторий для работы с таблицей пациентов (patients)."""

from database.database import QUERIES, get_connection
from models.patient import Patient


def _map(row) -> Patient:
    return Patient(*row)


def create(full_name: str, birth_date: str, policy_number: str, phone: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["patient_create"], (full_name, birth_date, policy_number, phone))
    patient_id = cur.lastrowid
    conn.commit()
    conn.close()
    return patient_id


def get_by_id(patient_id: int) -> Patient | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["patient_get_by_id"], (patient_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_by_policy(policy_number: str) -> Patient | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["patient_get_by_policy"], (policy_number,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[Patient]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["patient_get_all"])
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update(patient_id: int, full_name: str, birth_date: str, policy_number: str, phone: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        QUERIES["patient_update"],
        (full_name, birth_date, policy_number, phone, patient_id),
    )
    conn.commit()
    conn.close()


def delete(patient_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["patient_delete"], (patient_id,))
    conn.commit()
    conn.close()
