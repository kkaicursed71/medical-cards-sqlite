"""Модель данных медицинской карты (таблица medical_cards)."""

from dataclasses import dataclass


@dataclass
class MedicalCard:
    id: int
    patient_id: int
    card_number: str
    diagnosis: str
    created_at: str
    # Дополнительные служебные поля из таблицы patients (для отображения в интерфейсе)
    patient_full_name: str | None = None
    birth_date: str | None = None
    policy_number: str | None = None
    phone: str | None = None
