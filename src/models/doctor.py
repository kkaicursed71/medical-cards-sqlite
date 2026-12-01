"""Модель данных врача (таблица doctors)."""

from dataclasses import dataclass


@dataclass
class Doctor:
    id: int
    full_name: str
    specialty: str
    cabinet: str
