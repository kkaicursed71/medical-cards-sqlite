"""Модуль авторизации и регистрации пользователей в консольном интерфейсе."""

from models.user import User
from services import auth_service
from ui.common import clear_screen, input_non_empty, pause


def login() -> User | None:
    """Окно входа пользователя по логину и паролю."""
    clear_screen()
    print("=== Вход в систему ===")
    print("  0 — вернуться назад\n")

    login_value = input_non_empty("Логин: ", allow_cancel=True)
    if login_value is None:
        return None

    password_value = input_non_empty("Пароль: ", allow_cancel=True)
    if password_value is None:
        return None

    user = auth_service.authenticate(login_value, password_value)
    if not user:
        print("\n[!] Неверный логин или пароль.")
        pause()
        return None

    return user


def register_patient() -> User | None:
    """Окно самостоятельной регистрации пациента."""
    clear_screen()
    print("=== Регистрация нового пациента ===")
    print("  0 — вернуться назад (на любом шаге)\n")

    login_value = input_non_empty("Придумайте логин (минимум 3 символа): ", allow_cancel=True)
    if login_value is None:
        return None

    password_value = input_non_empty("Придумайте пароль (минимум 4 символа): ", allow_cancel=True)
    if password_value is None:
        return None

    policy_value = input(
        "Полис ОМС из 16 цифр для привязки карты (Enter — пропустить, 0 — отмена): "
    ).strip()
    if policy_value == "0":
        return None

    try:
        user = auth_service.register_patient(login_value, password_value, policy_value)
        print(f"\nРегистрация прошла успешно! Вы вошли как «{user.login}» ({user.role_name}).")
        pause()
        return user
    except ValueError as err:
        print(f"\n[!] Ошибка регистрации: {err}")
        pause()
        return None


def auth_screen() -> User | None:
    """Стартовое меню авторизации и регистрации. Возвращает User или None при выходе."""
    status_msg = ""
    while True:
        clear_screen()
        print("=" * 62)
        print("      СИСТЕМА УЧЁТА МЕДИЦИНСКИХ КАРТ ПОЛИКЛИНИКИ (SQLite)")
        print("=" * 62)
        print("  Тестовые аккаунты для проверки ролей:")
        print("    • Администратор:  admin  / admin123")
        print("    • Врач:           doctor / doc123")
        print("    • Пациент:        ivanov / pass123")
        print("-" * 62)
        print("  1. Войти в систему")
        print("  2. Зарегистрироваться (как пациент)")
        print("  0. Завершить работу программы")
        print("-" * 62)
        if status_msg:
            print(f"[!] {status_msg}")
            print("-" * 62)
            status_msg = ""

        choice = input("Выберите действие (0-2): ").strip()
        if choice == "1":
            user = login()
            if user:
                return user
        elif choice == "2":
            user = register_patient()
            if user:
                return user
        elif choice == "0":
            return None
        else:
            status_msg = "Неверный пункт меню. Введите 0, 1 или 2."
