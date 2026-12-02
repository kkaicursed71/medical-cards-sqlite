"""Репозиторий для работы с таблицей пользователей (users)."""

from database.database import QUERIES, get_connection
from models.user import ROLE_NAMES, User


def _map(row) -> User:
    user = User(*row)
    user.role_name = ROLE_NAMES.get(user.role, user.role)
    return user


def create(login: str, password: str, role: str, patient_id: int | None = None) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_create"], (login, password, role, patient_id))
    user_id = cur.lastrowid
    conn.commit()
    conn.close()
    return user_id


def get_by_id(user_id: int) -> User | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_get_by_id"], (user_id,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_by_login(login: str) -> User | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_get_by_login"], (login,))
    row = cur.fetchone()
    conn.close()
    return _map(row) if row else None


def get_all() -> list[User]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_get_all"])
    rows = cur.fetchall()
    conn.close()
    return [_map(r) for r in rows]


def update_patient_link(user_id: int, patient_id: int | None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_update_patient_link"], (patient_id, user_id))
    conn.commit()
    conn.close()


def update_password(user_id: int, password_hash: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_update_password"], (password_hash, user_id))
    conn.commit()
    conn.close()


def delete(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["user_delete"], (user_id,))
    conn.commit()
    conn.close()
