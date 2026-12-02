"""Консольные меню и навигация по разделам с разграничением ролей."""

from models.user import ROLE_ADMIN, ROLE_DOCTOR, User
from services import (
    auth_service,
    doctor_service,
    export_service,
    medical_card_service,
    visit_service,
)
from ui.common import (
    clear_screen,
    input_date,
    input_int,
    input_non_empty,
    input_policy,
    pause,
    print_cards,
    print_doctors,
    print_users,
    print_visits,
)


# ==================== РАЗДЕЛ МЕДИЦИНСКИХ КАРТ ====================


def handle_add_card(user: User) -> str:
    """Пошаговое добавление новой медицинской карты с возможностью выхода по '0'."""
    clear_screen()
    print("=== Добавление новой медицинской карты ===")
    print("  0 — вернуться в меню (доступно на любом шаге)\n")

    card_number = input_non_empty("Номер карты (например, МК-2026-006): ", allow_cancel=True)
    if card_number is None:
        return "Добавление медицинской карты отменено."

    full_name = input_non_empty("ФИО пациента: ", allow_cancel=True)
    if full_name is None:
        return "Добавление медицинской карты отменено."

    birth_date = input_date("Дата рождения (ДД.ММ.ГГГГ): ", allow_cancel=True)
    if birth_date is None:
        return "Добавление медицинской карты отменено."

    policy_number = input_policy(allow_cancel=True)
    if policy_number is None:
        return "Добавление медицинской карты отменено."

    diagnosis = input_non_empty("Диагноз / причина обращения: ", allow_cancel=True)
    if diagnosis is None:
        return "Добавление медицинской карты отменено."

    phone = input("Контактный телефон (Enter — пропустить, 0 — отмена): ").strip()
    if phone == "0":
        return "Добавление медицинской карты отменено."

    try:
        card = medical_card_service.create_medical_card(
            user, card_number, full_name, birth_date, policy_number, diagnosis, phone
        )
        print(f"\nМедицинская карта {card.card_number} успешно создана (ID карты: {card.id}).")
    except ValueError as err:
        print(f"\n[!] Ошибка: {err}")

    pause()
    return ""


def handle_search_cards():
    clear_screen()
    print("=== Поиск медицинской карты ===")
    print("  0 — вернуться назад\n")
    query = input_non_empty("Введите ФИО, номер карты, полис или диагноз: ", allow_cancel=True)
    if query is None:
        return

    try:
        results = medical_card_service.search_cards(query)
        clear_screen()
        print(f"=== Результаты поиска: «{query}» ===")
        print_cards(results)
    except ValueError as err:
        print(f"\n[!] Ошибка: {err}")
    pause()


def handle_edit_card(user: User):
    clear_screen()
    print("=== Редактирование медицинской карты ===")
    cards = medical_card_service.get_all_cards()
    print_cards(cards)
    if not cards:
        pause()
        return

    card_id = input_int("Введите ID карты (0 — отмена): ", allow_cancel=True)
    if card_id is None:
        return

    try:
        card = medical_card_service.get_card_by_id(card_id)
        print(f"\nПациент: {card.patient_full_name} (карта {card.card_number})")
        print("  1 — Изменить диагноз")
        print("  2 — Изменить телефон")
        print("  0 — Отмена")
        choice = input("Ваш выбор: ").strip()

        if choice == "1":
            new_diag = input_non_empty("Новый диагноз (0 — отмена): ", allow_cancel=True)
            if new_diag is None:
                return
            medical_card_service.update_card_diagnosis(user, card.id, new_diag)
            print("\nДиагноз успешно обновлён.")
        elif choice == "2":
            new_phone = input("Новый телефон (Enter — очистить, 0 — отмена): ").strip()
            if new_phone == "0":
                return
            medical_card_service.update_card_phone(user, card.id, new_phone)
            print("\nТелефон успешно обновлён.")
        elif choice == "0":
            return
        else:
            print("\nНеизвестный пункт.")
    except ValueError as err:
        print(f"\n[!] Ошибка: {err}")
    pause()


def handle_delete_card(user: User):
    clear_screen()
    print("=== Удаление медицинской карты ===")
    cards = medical_card_service.get_all_cards()
    print_cards(cards)
    if not cards:
        pause()
        return

    card_id = input_int("Введите ID карты для удаления (0 — отмена): ", allow_cancel=True)
    if card_id is None:
        return

    try:
        card = medical_card_service.get_card_by_id(card_id)
        confirm = (
            input(f"Удалить карту {card.card_number} ({card.patient_full_name})? (д/н): ")
            .strip()
            .lower()
        )
        if confirm in ("д", "да", "y", "yes"):
            medical_card_service.delete_medical_card(user, card.id)
            print("\nМедицинская карта и связанные данные удалены.")
        else:
            print("\nУдаление отменено.")
    except ValueError as err:
        print(f"\n[!] Ошибка: {err}")
    pause()


def cards_menu(user: User):
    """Подменю работы с медицинскими картами (для врача и администратора)."""
    status_msg = ""
    is_admin = user.role == ROLE_ADMIN

    while True:
        clear_screen()
        print(f"===== Раздел: Медицинские карты ({user.login} — {user.role_name}) =====")
        print("  1. Показать все медицинские карты")
        print("  2. Добавить новую медицинскую карту")
        print("  3. Найти медицинскую карту")
        print("  4. Редактировать диагноз или телефон")
        if is_admin:
            print("  5. Удалить медицинскую карту")
        print("  0. Назад в главное меню")
        print("-" * 60)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 60)
            status_msg = ""

        choice = input("Выберите действие: ").strip()
        if choice == "1":
            clear_screen()
            print("=== Все медицинские карты ===")
            print_cards(medical_card_service.get_all_cards())
            pause()
        elif choice == "2":
            status_msg = handle_add_card(user)
        elif choice == "3":
            handle_search_cards()
        elif choice == "4":
            handle_edit_card(user)
        elif choice == "5" and is_admin:
            handle_delete_card(user)
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."


# ==================== РАЗДЕЛ ПРИЁМОВ У ВРАЧЕЙ ====================


def visits_menu(user: User):
    """Подменю учёта приёмов пациентов у врачей."""
    status_msg = ""
    while True:
        clear_screen()
        print(f"===== Раздел: Приёмы у врачей ({user.login} — {user.role_name}) =====")
        print("  1. Показать все приёмы")
        print("  2. История приёмов по ID карты")
        print("  3. Записать новый приём")
        print("  4. Изменить заключение врача")
        print("  5. Удалить запись о приёме")
        print("  0. Назад в главное меню")
        print("-" * 60)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 60)
            status_msg = ""

        choice = input("Выберите действие: ").strip()
        if choice == "1":
            clear_screen()
            print("=== Все приёмы у врачей ===")
            print_visits(visit_service.get_all_visits())
            pause()
        elif choice == "2":
            clear_screen()
            print("=== История приёмов по медицинской карте ===")
            cards = medical_card_service.get_all_cards()
            print_cards(cards)
            if not cards:
                pause()
                continue
            card_id = input_int("Введите ID медицинской карты (0 — отмена): ", allow_cancel=True)
            if card_id is not None:
                try:
                    card = medical_card_service.get_card_by_id(card_id)
                    clear_screen()
                    print(f"=== История приёмов: карта {card.card_number} ({card.patient_full_name}) ===")
                    print_visits(visit_service.get_visits_by_card(card_id))
                except ValueError as err:
                    print(f"\n[!] Ошибка: {err}")
                pause()
        elif choice == "3":
            clear_screen()
            print("=== Запись нового приёма (0 — отмена на любом шаге) ===")
            cards = medical_card_service.get_all_cards()
            print_cards(cards)
            if not cards:
                pause()
                continue
            card_id = input_int("Введите ID медицинской карты: ", allow_cancel=True)
            if card_id is None:
                continue
            doctors = doctor_service.get_all_doctors()
            print_doctors(doctors)
            if not doctors:
                pause()
                continue
            doctor_id = input_int("Введите ID врача: ", allow_cancel=True)
            if doctor_id is None:
                continue
            visit_date = input_date("Дата приёма (ДД.ММ.ГГГГ): ", allow_cancel=True)
            if visit_date is None:
                continue
            notes = input_non_empty("Заключение врача: ", allow_cancel=True)
            if notes is None:
                continue
            try:
                visit = visit_service.create_visit(user, card_id, doctor_id, visit_date, notes)
                print(f"\nПриём #{visit.id} успешно добавлен в карту {visit.card_number}.")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "4":
            clear_screen()
            print("=== Редактирование заключения приёма ===")
            visits = visit_service.get_all_visits()
            print_visits(visits)
            if not visits:
                pause()
                continue
            visit_id = input_int("Введите ID приёма (0 — отмена): ", allow_cancel=True)
            if visit_id is None:
                continue
            new_notes = input_non_empty("Новое заключение (0 — отмена): ", allow_cancel=True)
            if new_notes is None:
                continue
            try:
                visit_service.update_visit_notes(user, visit_id, new_notes)
                print("\nЗаключение приёма успешно обновлено.")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "5":
            clear_screen()
            print("=== Удаление записи о приёме ===")
            visits = visit_service.get_all_visits()
            print_visits(visits)
            if not visits:
                pause()
                continue
            visit_id = input_int("Введите ID приёма для удаления (0 — отмена): ", allow_cancel=True)
            if visit_id is None:
                continue
            try:
                visit_service.delete_visit(user, visit_id)
                print("\nЗапись о приёме удалена.")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."


# ==================== РАЗДЕЛ ВРАЧЕЙ И ПОЛЬЗОВАТЕЛЕЙ (АДМИНИСТРАТОР) ====================


def doctors_admin_menu(user: User):
    """Подменю управления справочником врачей (только для администратора)."""
    status_msg = ""
    while True:
        clear_screen()
        print("===== Раздел: Управление врачами =====")
        print("  1. Показать список врачей")
        print("  2. Добавить врача")
        print("  3. Редактировать данные врача")
        print("  4. Удалить врача")
        print("  0. Назад в главное меню")
        print("-" * 55)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 55)
            status_msg = ""

        choice = input("Выберите действие: ").strip()
        if choice == "1":
            clear_screen()
            print("=== Список врачей ===")
            print_doctors(doctor_service.get_all_doctors())
            pause()
        elif choice == "2":
            clear_screen()
            print("=== Добавление врача (0 — отмена) ===")
            name = input_non_empty("ФИО врача: ", allow_cancel=True)
            if name is None:
                continue
            spec = input_non_empty("Специальность: ", allow_cancel=True)
            if spec is None:
                continue
            cab = input_non_empty("Кабинет: ", allow_cancel=True)
            if cab is None:
                continue
            try:
                doc = doctor_service.create_doctor(user, name, spec, cab)
                print(f"\nВрач «{doc.full_name}» добавлен (ID: {doc.id}).")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "3":
            clear_screen()
            print("=== Редактирование врача (0 — отмена) ===")
            doctors = doctor_service.get_all_doctors()
            print_doctors(doctors)
            if not doctors:
                pause()
                continue
            doc_id = input_int("Введите ID врача: ", allow_cancel=True)
            if doc_id is None:
                continue
            try:
                current = doctor_service.get_doctor_by_id(doc_id)
                print(f"Текущие данные: {current.full_name} | {current.specialty} | каб. {current.cabinet}")
                name = input_non_empty("Новое ФИО врача: ", allow_cancel=True)
                if name is None:
                    continue
                spec = input_non_empty("Новая специальность: ", allow_cancel=True)
                if spec is None:
                    continue
                cab = input_non_empty("Новый кабинет: ", allow_cancel=True)
                if cab is None:
                    continue
                doctor_service.update_doctor(user, doc_id, name, spec, cab)
                print("\nДанные врача успешно обновлены.")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "4":
            clear_screen()
            print("=== Удаление врача ===")
            doctors = doctor_service.get_all_doctors()
            print_doctors(doctors)
            if not doctors:
                pause()
                continue
            doc_id = input_int("Введите ID врача для удаления (0 — отмена): ", allow_cancel=True)
            if doc_id is None:
                continue
            try:
                doctor_service.delete_doctor(user, doc_id)
                print("\nВрач удалён из справочника.")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."


def users_admin_menu(user: User):
    """Подменю управления пользователями (только для администратора)."""
    status_msg = ""
    while True:
        clear_screen()
        print("===== Раздел: Управление пользователями =====")
        print("  1. Показать всех пользователей")
        print("  2. Добавить сотрудника (врача или администратора)")
        print("  3. Удалить пользователя")
        print("  0. Назад в главное меню")
        print("-" * 55)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 55)
            status_msg = ""

        choice = input("Выберите действие: ").strip()
        if choice == "1":
            clear_screen()
            print("=== Пользователи системы ===")
            print_users(auth_service.get_all_users(user))
            pause()
        elif choice == "2":
            clear_screen()
            print("=== Добавление сотрудника (0 — отмена) ===")
            login_val = input_non_empty("Логин сотрудника: ", allow_cancel=True)
            if login_val is None:
                continue
            pass_val = input_non_empty("Пароль (мин. 4 символа): ", allow_cancel=True)
            if pass_val is None:
                continue
            print("Выберите роль: 1 — Врач, 2 — Администратор")
            role_choice = input("Ваш выбор (1/2): ").strip()
            if role_choice == "1":
                role = ROLE_DOCTOR
            elif role_choice == "2":
                role = ROLE_ADMIN
            else:
                print("\nОтменено: неверный выбор роли.")
                pause()
                continue
            try:
                created = auth_service.create_staff_user(user, login_val, pass_val, role)
                print(f"\nСоздан пользователь «{created.login}» с ролью «{created.role_name}».")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "3":
            clear_screen()
            print("=== Удаление пользователя ===")
            print_users(auth_service.get_all_users(user))
            target_id = input_int("Введите ID пользователя для удаления (0 — отмена): ", allow_cancel=True)
            if target_id is None:
                continue
            try:
                auth_service.delete_user(user, target_id)
                print("\nПользователь удалён.")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."


# ==================== ГЛАВНЫЕ МЕНЮ ПО РОЛЯМ ====================


def patient_menu(user: User):
    """Главное меню для роли «Пациент»."""
    status_msg = ""
    while True:
        clear_screen()
        print(f"===== Личный кабинет пациента ({user.login}) =====")
        print("  1. Моя медицинская карта")
        print("  2. История моих приёмов у врачей")
        print("  3. Список врачей поликлиники")
        print("  4. Привязать медицинскую карту по полису ОМС")
        print("  0. Выйти из учётной записи")
        print("-" * 55)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 55)
            status_msg = ""

        choice = input("Выберите действие (0-4): ").strip()
        if choice == "1":
            clear_screen()
            print("=== Моя медицинская карта ===")
            card = medical_card_service.get_card_for_patient_user(user)
            if card:
                print_cards([card])
            else:
                print("\n[К вашему аккаунту ещё не привязана медицинская карта.]")
                print("Используйте пункт 4, чтобы привязать карту по 16-значному полису ОМС.")
            pause()
        elif choice == "2":
            clear_screen()
            print("=== История моих приёмов ===")
            if not user.patient_id:
                print("\n[Сначала привяжите медицинскую карту по полису ОМС (пункт 4).]")
            else:
                print_visits(visit_service.get_visits_for_patient_user(user))
            pause()
        elif choice == "3":
            clear_screen()
            print("=== Врачи поликлиники ===")
            print_doctors(doctor_service.get_all_doctors())
            pause()
        elif choice == "4":
            clear_screen()
            print("=== Привязка карты по полису ОМС (0 — отмена) ===")
            policy = input_policy(allow_cancel=True)
            if policy is None:
                continue
            try:
                user = auth_service.link_patient_by_policy(user, policy)
                print("\nМедицинская карта успешно привязана к вашему аккаунту!")
            except ValueError as err:
                print(f"\n[!] Ошибка: {err}")
            pause()
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."


def handle_export_data():
    """Выгружает медицинские карты со связанными данными в папку out/ (JSON, CSV, XML, YAML)."""
    clear_screen()
    print("=== Экспорт данных (JSON, CSV, XML, YAML) ===")
    count, paths = export_service.export_medical_cards()
    print(f"\nЭкспортировано медицинских карт (со связанными данными): {count}")
    print("Файлы сохранены в папку out/:")
    for fmt, file_path in paths.items():
        print(f"  • {fmt.upper():<4} -> {file_path}")
    pause()


def doctor_menu(user: User):
    """Главное меню для роли «Врач»."""
    status_msg = ""
    while True:
        clear_screen()
        print(f"===== Рабочее место врача ({user.login}) =====")
        print("  1. Медицинские карты пациентов")
        print("  2. Приёмы и назначения")
        print("  3. Справочник врачей")
        print("  4. Экспорт данных в JSON / CSV / XML / YAML (out/)")
        print("  0. Выйти из учётной записи")
        print("-" * 55)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 55)
            status_msg = ""

        choice = input("Выберите раздел (0-4): ").strip()
        if choice == "1":
            cards_menu(user)
        elif choice == "2":
            visits_menu(user)
        elif choice == "3":
            clear_screen()
            print("=== Справочник врачей ===")
            print_doctors(doctor_service.get_all_doctors())
            pause()
        elif choice == "4":
            handle_export_data()
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."


def admin_menu(user: User):
    """Главное меню для роли «Администратор»."""
    status_msg = ""
    while True:
        clear_screen()
        print(f"===== Панель администратора ({user.login}) =====")
        print("  1. Управление медицинскими картами")
        print("  2. Управление приёмами у врачей")
        print("  3. Управление справочником врачей")
        print("  4. Управление пользователями и ролями")
        print("  5. Экспорт данных в JSON / CSV / XML / YAML (out/)")
        print("  0. Выйти из учётной записи")
        print("-" * 55)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 55)
            status_msg = ""

        choice = input("Выберите раздел (0-5): ").strip()
        if choice == "1":
            cards_menu(user)
        elif choice == "2":
            visits_menu(user)
        elif choice == "3":
            doctors_admin_menu(user)
        elif choice == "4":
            users_admin_menu(user)
        elif choice == "5":
            handle_export_data()
        elif choice == "0":
            break
        else:
            status_msg = "Неверный пункт меню."
