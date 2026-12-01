"""Репозиторий для работы с таблицей приёмов (visits)."""

from database.database import QUERIES, get_connection
from models.visit import Visit


def _map(row) -> Visit:
    return Visit(*row)


def create(card_id: int, doctor_id: int, visit_date: str, notes: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_create"], (card_id, doctor_id, visit_date, notes))
    visit_id = cur.lastrowid
    conn.commit()
    conn.close()
    return visit_id


def get_by_id(visit_id: int) -> Visit | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_get_by_id"], (visit_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[Visit]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_get_all"])
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_card_id(card_id: int) -> list[Visit]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_get_by_card_id"], (card_id,))
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def get_by_doctor_id(doctor_id: int) -> list[Visit]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_get_by_doctor_id"], (doctor_id,))
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update_notes(visit_id: int, notes: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_update_notes"], (notes, visit_id))
    conn.commit()
    conn.close()


def delete(visit_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["visit_delete"], (visit_id,))
    conn.commit()
    conn.close()
