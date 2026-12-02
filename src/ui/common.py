"""Вспомогательные функции ввода и вывода для консольного интерфейса."""

import os
from datetime import datetime

from models.doctor import Doctor
from models.medical_card import MedicalCard
from models.user import User
from models.visit import Visit


def clear_screen():
    """Очищает экран консоли."""
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    """Ожидает нажатия Enter перед возвратом в меню."""
    input("\nНажмите Enter, чтобы продолжить...")


def input_non_empty(prompt: str, allow_cancel: bool = True) -> str | None:
    """Запрашивает непустую строку. При allow_cancel=True ввод '0' возвращает None."""
    while True:
        value = input(prompt).strip()
        if allow_cancel and value == "0":
            return None
        if value:
            return value
        print("Поле не может быть пустым. Попробуйте ещё раз.")


def input_int(prompt: str, allow_cancel: bool = True) -> int | None:
    """Запрашивает положительное целое число. Ввод '0' при allow_cancel=True возвращает None."""
    while True:
        raw = input(prompt).strip()
        if allow_cancel and raw == "0":
            return None
        if raw.isdigit() and int(raw) > 0:
            return int(raw)
        print("Введите корректное положительное число (или 0 для отмены).")


def input_date(prompt: str = "Дата (ДД.ММ.ГГГГ): ", allow_cancel: bool = True) -> str | None:
    """Запрашивает дату и проверяет формат ДД.ММ.ГГГГ. Ввод '0' отменяет ввод."""
    while True:
        value = input(prompt).strip()
        if allow_cancel and value == "0":
            return None
        try:
            datetime.strptime(value, "%d.%m.%Y")
            return value
        except ValueError:
            print("Неверный формат даты. Пример: 14.03.1998")


def input_policy(allow_cancel: bool = True) -> str | None:
    """Запрашивает 16-значный полис ОМС. Ввод '0' отменяет ввод."""
    while True:
        value = input("Номер полиса ОМС (16 цифр): ").strip().replace(" ", "")
        if allow_cancel and value == "0":
            return None
        if value.isdigit() and len(value) == 16:
            return value
        print("Полис ОМС должен состоять ровно из 16 цифр.")


def print_cards(cards: list[MedicalCard]):
    """Выводит список объектов MedicalCard."""
    if not cards:
        print("\n[Записи медицинских карт не найдены]")
        return

    print(f"\nНайдено медицинских карт: {len(cards)}")
    print("-" * 78)
    for card in cards:
        print(f"ID карты: {card.id} | Номер: {card.card_number} | Создана: {card.created_at}")
        print(f"  ФИО пациента:  {card.patient_full_name}")
        print(f"  Дата рождения: {card.birth_date} | Полис ОМС: {card.policy_number}")
        print(f"  Диагноз:       {card.diagnosis}")
        print(f"  Телефон:       {card.phone or 'не указан'}")
        print("-" * 78)


def print_doctors(doctors: list[Doctor]):
    """Выводит список объектов Doctor."""
    if not doctors:
        print("\n[Список врачей пуст]")
        return

    print(f"\nВсего врачей: {len(doctors)}")
    print("-" * 78)
    for doc in doctors:
        print(f"ID: {doc.id} | {doc.full_name} — {doc.specialty} (каб. {doc.cabinet})")
    print("-" * 78)


def print_visits(visits: list[Visit]):
    """Выводит список объектов Visit."""
    if not visits:
        print("\n[Записей о приёмах пока нет]")
        return

    print(f"\nВсего приёмов: {len(visits)}")
    print("-" * 78)
    for v in visits:
        print(f"ID приёма: {v.id} | Дата: {v.visit_date} | Карта: {v.card_number} ({v.patient_full_name})")
        print(f"  Врач:       {v.doctor_full_name} ({v.doctor_specialty}, каб. {v.cabinet})")
        print(f"  Заключение: {v.notes}")
        print("-" * 78)


def print_users(users: list[User]):
    """Выводит список пользователей системы."""
    print(f"\nВсего пользователей: {len(users)}")
    print("-" * 78)
    for u in users:
        link_info = f"patient_id={u.patient_id}" if u.patient_id else "без привязки"
        print(f"ID: {u.id} | Логин: {u.login:<14} | Роль: {u.role_name:<14} | {link_info}")
    print("-" * 78)
