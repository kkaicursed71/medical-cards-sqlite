"""Репозиторий для работы с таблицей врачей (doctors)."""

from database.database import QUERIES, get_connection
from models.doctor import Doctor


def _map(row) -> Doctor:
    return Doctor(*row)


def create(full_name: str, specialty: str, cabinet: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["doctor_create"], (full_name, specialty, cabinet))
    doctor_id = cur.lastrowid
    conn.commit()
    conn.close()
    return doctor_id


def get_by_id(doctor_id: int) -> Doctor | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["doctor_get_by_id"], (doctor_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[Doctor]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["doctor_get_all"])
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update(doctor_id: int, full_name: str, specialty: str, cabinet: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        QUERIES["doctor_update"],
        (full_name, specialty, cabinet, doctor_id),
    )
    conn.commit()
    conn.close()


def delete(doctor_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["doctor_delete"], (doctor_id,))
    conn.commit()
    conn.close()
