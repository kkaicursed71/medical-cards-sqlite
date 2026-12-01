"""Репозиторий для работы с таблицей медицинских карт (medical_cards)."""

from database.database import QUERIES, get_connection
from models.medical_card import MedicalCard


def _map(row) -> MedicalCard:
    return MedicalCard(*row)


def create(patient_id: int, card_number: str, diagnosis: str, created_at: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        QUERIES["card_create"],
        (patient_id, card_number, diagnosis, created_at),
    )
    card_id = cur.lastrowid
    conn.commit()
    conn.close()
    return card_id


def get_by_id(card_id: int) -> MedicalCard | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_get_by_id"], (card_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_by_patient_id(patient_id: int) -> MedicalCard | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_get_by_patient_id"], (patient_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_by_number(card_number: str) -> MedicalCard | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_get_by_number"], (card_number,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[MedicalCard]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_get_all"])
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def search(query: str) -> list[MedicalCard]:
    pattern = f"%{query.strip()}%"
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_search"], (pattern, pattern, pattern, pattern))
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update_diagnosis(card_id: int, diagnosis: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_update_diagnosis"], (diagnosis, card_id))
    conn.commit()
    conn.close()


def delete(card_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_delete"], (card_id,))
    conn.commit()
    conn.close()
