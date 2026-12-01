"""Сервис бизнес-логики для работы с пациентами и медицинскими картами."""

from datetime import datetime

from models.medical_card import MedicalCard
from models.user import ROLE_ADMIN, ROLE_DOCTOR, User
from repositories import medical_card_repository, patient_repository


def validate_date(date_text: str, field_label: str = "Дата") -> str:
    """Проверяет строгий формат даты ДД.ММ.ГГГГ."""
    clean = date_text.strip()
    try:
        datetime.strptime(clean, "%d.%m.%Y")
        return clean
    except ValueError as exc:
        raise ValueError(f"{field_label} должна быть в формате ДД.ММ.ГГГГ (например, 14.03.1998).") from exc


def validate_policy(policy_text: str) -> str:
    """Проверяет, что полис ОМС состоит ровно из 16 цифр."""
    clean = policy_text.strip().replace(" ", "")
    if not (clean.isdigit() and len(clean) == 16):
        raise ValueError("Полис ОМС должен состоять ровно из 16 цифр.")
    return clean


def _require_staff(user: User):
    if user.role not in (ROLE_ADMIN, ROLE_DOCTOR):
        raise ValueError("Операция доступна только врачу или администратору.")


def get_all_cards() -> list[MedicalCard]:
    """Возвращает все медицинские карты с данными пациентов."""
    return medical_card_repository.get_all()


def get_card_by_id(card_id: int) -> MedicalCard:
    """Возвращает медицинскую карту по ID карты или вызывает ошибку, если не найдена."""
    card = medical_card_repository.get_by_id(card_id)
    if not card:
        raise ValueError(f"Медицинская карта с ID {card_id} не найдена.")
    return card


def get_card_for_patient_user(user: User) -> MedicalCard | None:
    """Возвращает медицинскую карту, привязанную к аккаунту пациента."""
    if not user.patient_id:
        return None
    return medical_card_repository.get_by_patient_id(user.patient_id)


def search_cards(query: str) -> list[MedicalCard]:
    """Выполняет поиск медицинских карт по ФИО, номеру карты, полису или диагнозу."""
    clean = query.strip()
    if not clean:
        raise ValueError("Поисковый запрос не может быть пустым.")
    return medical_card_repository.search(clean)


def create_medical_card(
    current_user: User,
    card_number: str,
    full_name: str,
    birth_date: str,
    policy_number: str,
    diagnosis: str,
    phone: str = "",
) -> MedicalCard:
    """Проверяет данные, исключает дубликаты и создаёт пациента вместе с медицинской картой."""
    _require_staff(current_user)

    card_num_clean = card_number.strip()
    name_clean = full_name.strip()
    diag_clean = diagnosis.strip()
    phone_clean = phone.strip()

    if not card_num_clean:
        raise ValueError("Номер медицинской карты не может быть пустым.")
    if not name_clean:
        raise ValueError("ФИО пациента не может быть пустым.")
    if not diag_clean:
        raise ValueError("Диагноз не может быть пустым.")

    valid_birth_date = validate_date(birth_date, "Дата рождения")
    valid_policy = validate_policy(policy_number)

    if medical_card_repository.get_by_number(card_num_clean):
        raise ValueError(f"Медицинская карта с номером «{card_num_clean}» уже существует.")

    if patient_repository.get_by_policy(valid_policy):
        raise ValueError(f"Пациент с полисом ОМС {valid_policy} уже зарегистрирован.")

    created_at = datetime.now().strftime("%d.%m.%Y %H:%M")
    patient_id = patient_repository.create(name_clean, valid_birth_date, valid_policy, phone_clean)
    card_id = medical_card_repository.create(patient_id, card_num_clean, diag_clean, created_at)
    return medical_card_repository.get_by_id(card_id)


def update_card_diagnosis(current_user: User, card_id: int, new_diagnosis: str) -> MedicalCard:
    """Обновляет диагноз в медицинской карте."""
    _require_staff(current_user)
    card = get_card_by_id(card_id)

    diag_clean = new_diagnosis.strip()
    if not diag_clean:
        raise ValueError("Новый диагноз не может быть пустым.")

    medical_card_repository.update_diagnosis(card.id, diag_clean)
    return medical_card_repository.get_by_id(card.id)


def update_card_phone(current_user: User, card_id: int, new_phone: str) -> MedicalCard:
    """Обновляет контактный телефон пациента по ID медицинской карты."""
    _require_staff(current_user)
    card = get_card_by_id(card_id)
    patient = patient_repository.get_by_id(card.patient_id)
    if not patient:
        raise ValueError("Связанный профиль пациента не найден.")

    patient_repository.update(
        patient.id,
        patient.full_name,
        patient.birth_date,
        patient.policy_number,
        new_phone.strip(),
    )
    return medical_card_repository.get_by_id(card.id)


def delete_medical_card(current_user: User, card_id: int):
    """Удаляет пациента и его медицинскую карту (доступно только администратору)."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Удалять медицинские карты может только администратор.")

    card = get_card_by_id(card_id)
    patient_repository.delete(card.patient_id)
