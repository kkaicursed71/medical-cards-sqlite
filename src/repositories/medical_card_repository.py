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


def get_all_with_relations() -> list[dict]:
    """
    Извлекает все медицинские карты одним SQL-запросом (JOIN patients + LEFT JOIN visits/doctors)
    и группирует связанные данные во вложенные структуры (patient и visits).
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(QUERIES["card_export_with_relations"])
    rows = cur.fetchall()
    conn.close()

    cards_by_id: dict[int, dict] = {}
    for row in rows:
        (
            card_id,
            card_number,
            diagnosis,
            created_at,
            patient_id,
            patient_full_name,
            patient_birth_date,
            patient_policy_number,
            patient_phone,
            visit_id,
            visit_date,
            doctor_name,
            doctor_specialty,
            visit_notes,
        ) = row

        if card_id not in cards_by_id:
            cards_by_id[card_id] = {
                "id": card_id,
                "card_number": card_number,
                "diagnosis": diagnosis,
                "created_at": created_at,
                "patient": {
                    "id": patient_id,
                    "full_name": patient_full_name,
                    "birth_date": patient_birth_date,
                    "policy_number": patient_policy_number,
                    "phone": patient_phone or "",
                },
                "visits": [],
            }

        if visit_id is not None:
            cards_by_id[card_id]["visits"].append(
                {
                    "id": visit_id,
                    "visit_date": visit_date,
                    "doctor": f"{doctor_name} ({doctor_specialty})",
                    "notes": visit_notes,
                }
            )

    return list(cards_by_id.values())
