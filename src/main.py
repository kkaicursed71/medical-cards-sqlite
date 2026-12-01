"""
Консольное приложение: Учёт медицинских карт пациентов.
Запуск из корня проекта: python src/main.py
"""

import os
from datetime import datetime
import database


def clear_screen():
    """Очищает экран консоли, чтобы оставалось только активное окно."""
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    """Ожидает нажатия Enter перед очисткой экрана и возвратом в главное меню."""
    input("\nНажмите Enter, чтобы вернуться в меню...")


def print_menu(status_message=""):
    """Выводит чистое главное меню приложения."""
    clear_screen()
    print("=" * 56)
    print("        УЧЁТ МЕДИЦИНСКИХ КАРТ ПАЦИЕНТОВ (SQLite)")
    print("=" * 56)
    print("  1. Показать все медицинские карты")
    print("  2. Добавить новую медицинскую карту")
    print("  3. Найти пациента (ФИО / карта / полис / диагноз)")
    print("  4. Редактировать диагноз или телефон")
    print("  5. Удалить медицинскую карту")
    print("  6. История приёмов пациента")
    print("  7. Записать приём у врача")
    print("  8. Список врачей")
    print("  0. Выход из программы")
    print("-" * 56)
    if status_message:
        print(f"[!] {status_message}")
        print("-" * 56)


def print_patients(patients):
    """Красиво выводит список пациентов в активном окне консоли."""
    if not patients:
        print("\n[База данных пуста или по запросу ничего не найдено]")
        return

    print(f"\nНайдено записей: {len(patients)}")
    print("-" * 78)
    for row in patients:
        print(f"ID: {row['id']} | Карта: {row['card_number']} | Создана: {row['created_at']}")
        print(f"  ФИО:           {row['full_name']}")
        print(f"  Дата рождения: {row['birth_date']} | Полис ОМС: {row['policy_number']}")
        print(f"  Диагноз:       {row['diagnosis']}")
        print(f"  Телефон:       {row['phone'] or 'не указан'}")
        print("-" * 78)


def print_doctors(doctors):
    """Выводит список врачей из таблицы doctors."""
    if not doctors:
        print("\n[Список врачей пуст]")
        return

    print(f"\nВсего врачей: {len(doctors)}")
    print("-" * 78)
    for doc in doctors:
        print(f"ID: {doc['id']} | {doc['full_name']} — {doc['specialty']} (каб. {doc['cabinet']})")
    print("-" * 78)


def input_non_empty(prompt, allow_cancel=False):
    """Запрашивает у пользователя непустую строку. При allow_cancel=True ввод '0' возвращает None."""
    while True:
        value = input(prompt).strip()
        if allow_cancel and value == "0":
            return None
        if value:
            return value
        print("Поле не может быть пустым. Попробуйте ещё раз.")


def input_date(prompt="Дата (ДД.ММ.ГГГГ): ", allow_cancel=False):
    """Запрашивает дату и проверяет формат ДД.ММ.ГГГГ. При allow_cancel=True ввод '0' возвращает None."""
    while True:
        value = input(prompt).strip()
        if allow_cancel and value == "0":
            return None
        try:
            datetime.strptime(value, "%d.%m.%Y")
            return value
        except ValueError:
            print("Неверный формат даты. Пример: 14.03.1998")


def input_policy_number(allow_cancel=False):
    """Запрашивает номер полиса ОМС (16 цифр). При allow_cancel=True ввод '0' возвращает None."""
    while True:
        value = input("Номер полиса ОМС (16 цифр): ").strip().replace(" ", "")
        if allow_cancel and value == "0":
            return None
        if value.isdigit() and len(value) == 16:
            return value
        print("Полис ОМС должен состоять ровно из 16 цифр.")


def handle_show_all():
    """Окно просмотра всех медицинских карт."""
    clear_screen()
    print("=== Все медицинские карты ===")
    patients = database.get_all_patients()
    print_patients(patients)
    pause()


def handle_add_patient():
    """Окно добавления новой медицинской карты с возможностью выхода в меню."""
    clear_screen()
    print("=== Добавление новой медицинской карты ===")
    print("  0 — вернуться в главное меню (доступно на любом шаге)\n")

    card_number = input_non_empty("Номер карты (например, МК-2026-006): ", allow_cancel=True)
    if card_number is None:
        return "Добавление медицинской карты отменено."

    full_name = input_non_empty("ФИО пациента: ", allow_cancel=True)
    if full_name is None:
        return "Добавление медицинской карты отменено."

    birth_date = input_date("Дата рождения (ДД.ММ.ГГГГ): ", allow_cancel=True)
    if birth_date is None:
        return "Добавление медицинской карты отменено."

    policy_number = input_policy_number(allow_cancel=True)
    if policy_number is None:
        return "Добавление медицинской карты отменено."

    diagnosis = input_non_empty("Диагноз / причина обращения: ", allow_cancel=True)
    if diagnosis is None:
        return "Добавление медицинской карты отменено."

    phone = input("Контактный телефон (можно оставить пустым, 0 — отмена): ").strip()
    if phone == "0":
        return "Добавление медицинской карты отменено."

    ok, message = database.add_patient(
        card_number, full_name, birth_date, policy_number, diagnosis, phone
    )
    print(f"\n{message}")
    pause()
    return ""


def handle_search():
    """Окно поиска медицинских карт."""
    clear_screen()
    print("=== Поиск пациента ===")
    query = input_non_empty("Введите ФИО, номер карты, полис или диагноз: ")
    results = database.search_patients(query)

    clear_screen()
    print(f"=== Результаты поиска: «{query}» ===")
    print_patients(results)
    pause()


def handle_edit():
    """Окно редактирования диагноза или телефона по ID."""
    clear_screen()
    print("=== Редактирование записи ===")
    raw_id = input("Введите ID пациента для редактирования: ").strip()
    if not raw_id.isdigit():
        print("Ошибка: ID должен быть целым числом.")
        pause()
        return

    patient = database.get_patient_by_id(int(raw_id))
    if not patient:
        print(f"Пациент с ID {raw_id} не найден.")
        pause()
        return

    print(f"Выбран пациент: {patient['full_name']} (карта {patient['card_number']})")
    print("Что изменить? 1 — Диагноз, 2 — Телефон")
    field_choice = input("Ваш выбор (1/2): ").strip()

    if field_choice == "1":
        new_val = input_non_empty("Новый диагноз: ")
        ok, msg = database.update_patient_field(patient["id"], "diagnosis", new_val)
        print(f"\n{msg}")
    elif field_choice == "2":
        new_val = input("Новый телефон: ").strip()
        ok, msg = database.update_patient_field(patient["id"], "phone", new_val)
        print(f"\n{msg}")
    else:
        print("Редактирование отменено: неизвестный пункт.")
    pause()


def handle_delete():
    """Окно удаления медицинской карты с подтверждением."""
    clear_screen()
    print("=== Удаление медицинской карты ===")
    raw_id = input("Введите ID пациента для удаления: ").strip()
    if not raw_id.isdigit():
        print("Ошибка: ID должен быть целым числом.")
        pause()
        return

    patient = database.get_patient_by_id(int(raw_id))
    if not patient:
        print(f"Пациент с ID {raw_id} не найден.")
        pause()
        return

    print(f"Вы действительно хотите удалить карту {patient['card_number']} ({patient['full_name']})?")
    confirm = input("Подтвердите удаление (д/н): ").strip().lower()
    if confirm in ("д", "да", "y", "yes"):
        ok, msg = database.delete_patient(patient["id"])
        print(f"\n{msg}")
    else:
        print("Удаление отменено.")
    pause()


def handle_show_visits():
    """Окно просмотра истории приёмов выбранного пациента."""
    clear_screen()
    print("=== История приёмов пациента ===")
    raw_id = input("Введите ID пациента: ").strip()
    if not raw_id.isdigit():
        print("Ошибка: ID должен быть целым числом.")
        pause()
        return

    patient = database.get_patient_by_id(int(raw_id))
    if not patient:
        print(f"Пациент с ID {raw_id} не найден.")
        pause()
        return

    visits = database.get_visits_by_patient(patient["id"])
    print(f"\nПациент: {patient['full_name']} | Карта: {patient['card_number']}")
    if not visits:
        print("\n[Записей о приёмах пока нет]")
    else:
        print(f"Всего приёмов: {len(visits)}")
        print("-" * 78)
        for v in visits:
            print(f"Приём #{v['id']} | Дата: {v['visit_date']}")
            print(f"  Врач:       {v['doctor_name']} ({v['specialty']}, каб. {v['cabinet']})")
            print(f"  Заключение: {v['notes']}")
            print("-" * 78)
    pause()


def handle_add_visit():
    """Окно добавления нового приёма у врача."""
    clear_screen()
    print("=== Запись нового приёма ===")
    raw_pid = input("Введите ID пациента: ").strip()
    if not raw_pid.isdigit():
        print("Ошибка: ID пациента должен быть целым числом.")
        pause()
        return

    patient = database.get_patient_by_id(int(raw_pid))
    if not patient:
        print(f"Пациент с ID {raw_pid} не найден.")
        pause()
        return

    print(f"Пациент: {patient['full_name']} (карта {patient['card_number']})")
    doctors = database.get_all_doctors()
    print_doctors(doctors)

    raw_did = input("Введите ID врача: ").strip()
    if not raw_did.isdigit():
        print("Ошибка: ID врача должен быть целым числом.")
        pause()
        return

    visit_date = input_date("Дата приёма (ДД.ММ.ГГГГ): ")
    notes = input_non_empty("Заключение / заметки врача: ")

    ok, msg = database.add_visit(patient["id"], int(raw_did), visit_date, notes)
    print(f"\n{msg}")
    pause()


def handle_show_doctors():
    """Окно просмотра списка врачей."""
    clear_screen()
    print("=== Список врачей ===")
    doctors = database.get_all_doctors()
    print_doctors(doctors)
    pause()


def main():
    """Точка входа: инициализация базы и главный цикл меню."""
    database.init_db()
    status_message = "База данных medical_cards.db успешно подключена."

    while True:
        print_menu(status_message)
        status_message = ""
        choice = input("Выберите пункт меню (0-8): ").strip()

        if choice == "1":
            handle_show_all()
        elif choice == "2":
            status_message = handle_add_patient() or ""
        elif choice == "3":
            handle_search()
        elif choice == "4":
            handle_edit()
        elif choice == "5":
            handle_delete()
        elif choice == "6":
            handle_show_visits()
        elif choice == "7":
            handle_add_visit()
        elif choice == "8":
            handle_show_doctors()
        elif choice == "0":
            clear_screen()
            print("Работа программы завершена. До свидания!")
            break
        else:
            status_message = "Неверный пункт меню. Введите цифру от 0 до 8."


if __name__ == "__main__":
    main()
