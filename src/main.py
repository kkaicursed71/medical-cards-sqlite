"""
Точка входа многослойного консольного приложения «Учёт медицинских карт пациентов».
Запуск из корня проекта: python src/main.py
"""

from database.database import init_db
from models.user import ROLE_ADMIN, ROLE_DOCTOR, ROLE_PATIENT
from ui.auth import auth_screen
from ui.common import clear_screen
from ui.menus import admin_menu, doctor_menu, patient_menu


def main():
    """Инициализирует базу данных и запускает цикл авторизации и ролевых меню."""
    init_db()

    while True:
        user = auth_screen()
        if user is None:
            clear_screen()
            print("Работа программы завершена. До свидания!")
            break

        if user.role == ROLE_ADMIN:
            admin_menu(user)
        elif user.role == ROLE_DOCTOR:
            doctor_menu(user)
        elif user.role == ROLE_PATIENT:
            patient_menu(user)


if __name__ == "__main__":
    main()
