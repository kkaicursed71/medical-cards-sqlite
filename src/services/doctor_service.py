"""Сервис бизнес-логики для работы со справочником врачей."""

from models.doctor import Doctor
from models.user import ROLE_ADMIN, User
from repositories import doctor_repository, visit_repository


def get_all_doctors() -> list[Doctor]:
    """Возвращает список всех врачей поликлиники."""
    return doctor_repository.get_all()


def get_doctor_by_id(doctor_id: int) -> Doctor:
    """Возвращает врача по ID или выбрасывает ошибку, если врач не найден."""
    doctor = doctor_repository.get_by_id(doctor_id)
    if not doctor:
        raise ValueError(f"Врач с ID {doctor_id} не найден.")
    return doctor


def create_doctor(current_user: User, full_name: str, specialty: str, cabinet: str) -> Doctor:
    """Добавляет нового врача с проверкой дубликатов (только для администратора)."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Добавлять врачей может только администратор.")

    name_clean = full_name.strip()
    spec_clean = specialty.strip()
    cab_clean = cabinet.strip()

    if not name_clean:
        raise ValueError("ФИО врача не может быть пустым.")
    if not spec_clean:
        raise ValueError("Специальность не может быть пустой.")
    if not cab_clean:
        raise ValueError("Номер кабинета не может быть пустым.")

    for doc in doctor_repository.get_all():
        if (
            doc.full_name.lower() == name_clean.lower()
            and doc.specialty.lower() == spec_clean.lower()
        ):
            raise ValueError("Такой врач с этой специальностью уже есть в справочнике.")

    doctor_id = doctor_repository.create(name_clean, spec_clean, cab_clean)
    return doctor_repository.get_by_id(doctor_id)


def update_doctor(
    current_user: User,
    doctor_id: int,
    full_name: str,
    specialty: str,
    cabinet: str,
) -> Doctor:
    """Обновляет данные врача (только для администратора)."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Редактировать данные врачей может только администратор.")

    get_doctor_by_id(doctor_id)
    name_clean = full_name.strip()
    spec_clean = specialty.strip()
    cab_clean = cabinet.strip()

    if not name_clean or not spec_clean or not cab_clean:
        raise ValueError("Все поля врача (ФИО, специальность, кабинет) должны быть заполнены.")

    doctor_repository.update(doctor_id, name_clean, spec_clean, cab_clean)
    return doctor_repository.get_by_id(doctor_id)


def delete_doctor(current_user: User, doctor_id: int):
    """Удаляет врача из справочника, если у него нет сохранённых приёмов."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Удалять врачей может только администратор.")

    get_doctor_by_id(doctor_id)
    existing_visits = visit_repository.get_by_doctor_id(doctor_id)
    if existing_visits:
        raise ValueError(
            "Нельзя удалить врача, так как в базе есть связанные с ним записи о приёмах."
        )

    doctor_repository.delete(doctor_id)
