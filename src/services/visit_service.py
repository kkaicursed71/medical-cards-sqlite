"""Сервис бизнес-логики для учёта приёмов у врачей."""

from models.user import ROLE_ADMIN, ROLE_DOCTOR, User
from models.visit import Visit
from repositories import doctor_repository, medical_card_repository, visit_repository
from services.medical_card_service import validate_date


def _require_staff(user: User):
    if user.role not in (ROLE_ADMIN, ROLE_DOCTOR):
        raise ValueError("Управление приёмами доступно только врачу или администратору.")


def get_all_visits() -> list[Visit]:
    """Возвращает все записи о приёмах."""
    return visit_repository.get_all()


def get_visits_by_card(card_id: int) -> list[Visit]:
    """Возвращает историю приёмов по ID медицинской карты."""
    if not medical_card_repository.get_by_id(card_id):
        raise ValueError(f"Медицинская карта с ID {card_id} не найдена.")
    return visit_repository.get_by_card_id(card_id)


def get_visits_for_patient_user(user: User) -> list[Visit]:
    """Возвращает историю приёмов для авторизованного пациента."""
    if not user.patient_id:
        return []
    card = medical_card_repository.get_by_patient_id(user.patient_id)
    if not card:
        return []
    return visit_repository.get_by_card_id(card.id)


def create_visit(
    current_user: User,
    card_id: int,
    doctor_id: int,
    visit_date: str,
    notes: str,
) -> Visit:
    """Проверяет существование карты и врача и создаёт запись о приёме."""
    _require_staff(current_user)

    if not medical_card_repository.get_by_id(card_id):
        raise ValueError(f"Медицинская карта с ID {card_id} не найдена.")
    if not doctor_repository.get_by_id(doctor_id):
        raise ValueError(f"Врач с ID {doctor_id} не найден.")

    valid_date = validate_date(visit_date, "Дата приёма")
    notes_clean = notes.strip()
    if not notes_clean:
        raise ValueError("Заключение врача не может быть пустым.")

    visit_id = visit_repository.create(card_id, doctor_id, valid_date, notes_clean)
    return visit_repository.get_by_id(visit_id)


def update_visit_notes(current_user: User, visit_id: int, new_notes: str) -> Visit:
    """Обновляет заключение врача в существующей записи о приёме."""
    _require_staff(current_user)
    visit = visit_repository.get_by_id(visit_id)
    if not visit:
        raise ValueError(f"Приём с ID {visit_id} не найден.")

    notes_clean = new_notes.strip()
    if not notes_clean:
        raise ValueError("Заключение врача не может быть пустым.")

    visit_repository.update_notes(visit_id, notes_clean)
    return visit_repository.get_by_id(visit_id)


def delete_visit(current_user: User, visit_id: int):
    """Удаляет запись о приёме по ID."""
    _require_staff(current_user)
    if not visit_repository.get_by_id(visit_id):
        raise ValueError(f"Приём с ID {visit_id} не найден.")
    visit_repository.delete(visit_id)
