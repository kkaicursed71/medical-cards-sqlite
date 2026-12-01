"""Модель данных пациента (таблица patients)."""

from dataclasses import dataclass


@dataclass
class Patient:
    id: int
    full_name: str
    birth_date: str
    policy_number: str
    phone: str = ""
