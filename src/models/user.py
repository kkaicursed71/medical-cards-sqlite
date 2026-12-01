"""Модель данных пользователя системы (таблица users)."""

from dataclasses import dataclass

ROLE_ADMIN = "admin"
ROLE_DOCTOR = "doctor"
ROLE_PATIENT = "patient"

ROLE_NAMES = {
    ROLE_ADMIN: "Администратор",
    ROLE_DOCTOR: "Врач",
    ROLE_PATIENT: "Пациент",
}


@dataclass
class User:
    id: int
    login: str
    password: str
    role: str
    patient_id: int | None = None
    # Служебное поле с человекочитаемым названием роли
    role_name: str | None = None
