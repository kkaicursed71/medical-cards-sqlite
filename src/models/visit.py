"""Модель данных приёма у врача (таблица visits)."""

from dataclasses import dataclass


@dataclass
class Visit:
    id: int
    card_id: int
    doctor_id: int
    visit_date: str
    notes: str
    # Дополнительные служебные поля из связанных таблиц (для отображения в интерфейсе)
    card_number: str | None = None
    patient_full_name: str | None = None
    doctor_full_name: str | None = None
    doctor_specialty: str | None = None
    cabinet: str | None = None
