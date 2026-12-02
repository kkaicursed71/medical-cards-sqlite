"""Сервис авторизации, регистрации и управления пользователями (с хэшированием паролей)."""

import hashlib
import hmac
import secrets

from models.user import ROLE_ADMIN, ROLE_DOCTOR, ROLE_PATIENT, User
from repositories import patient_repository, user_repository

HASH_PREFIX = "pbkdf2_sha256$"
PBKDF2_ITERATIONS = 100_000


def is_password_hashed(stored_value: str) -> bool:
    """Проверяет, сохранён ли пароль уже в виде хэша PBKDF2-SHA256."""
    return isinstance(stored_value, str) and stored_value.startswith(HASH_PREFIX)


def hash_password(password: str) -> str:
    """Хэширует пароль алгоритмом PBKDF2-HMAC-SHA256 со случайной 16-байтной солью."""
    salt_hex = secrets.token_hex(16)
    derived_key = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt_hex),
        PBKDF2_ITERATIONS,
    )
    return f"{HASH_PREFIX}{salt_hex}${derived_key.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Проверяет соответствие введённого пароля сохранённому хэшу."""
    if not is_password_hashed(stored_hash):
        return False

    parts = stored_hash.split("$")
    if len(parts) != 3:
        return False

    _, salt_hex, expected_hex = parts
    try:
        actual_hex = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            PBKDF2_ITERATIONS,
        ).hex()
    except ValueError:
        return False

    return hmac.compare_digest(actual_hex, expected_hex)


def authenticate(login: str, password: str) -> User | None:
    """Проверяет логин и хэш пароля пользователя."""
    login_clean = login.strip()
    if not login_clean or not password:
        return None

    user = user_repository.get_by_login(login_clean)
    if not user or not verify_password(password, user.password):
        return None
    return user


def register_patient(login: str, password: str, policy_number: str = "") -> User:
    """Регистрирует нового пользователя с ролью 'patient' и сохраняет хэш пароля."""
    login_clean = login.strip()
    if not login_clean:
        raise ValueError("Логин не может быть пустым.")
    if len(login_clean) < 3:
        raise ValueError("Логин должен содержать минимум 3 символа.")
    if len(password) < 4:
        raise ValueError("Пароль должен содержать минимум 4 символа.")

    if user_repository.get_by_login(login_clean):
        raise ValueError("Пользователь с таким логином уже существует.")

    patient_id = None
    policy_clean = policy_number.strip().replace(" ", "")
    if policy_clean:
        if not (policy_clean.isdigit() and len(policy_clean) == 16):
            raise ValueError("Полис ОМС должен состоять ровно из 16 цифр.")
        patient = patient_repository.get_by_policy(policy_clean)
        if not patient:
            raise ValueError("Пациент с указанным полисом ОМС не найден в базе поликлиники.")
        for existing_user in user_repository.get_all():
            if existing_user.patient_id == patient.id:
                raise ValueError("К этому полису ОМС уже привязан другой аккаунт.")
        patient_id = patient.id

    password_hash = hash_password(password)
    user_id = user_repository.create(login_clean, password_hash, ROLE_PATIENT, patient_id)
    return user_repository.get_by_id(user_id)


def link_patient_by_policy(current_user: User, policy_number: str) -> User:
    """Привязывает аккаунт пациента к его медицинской карте по номеру полиса ОМС."""
    if current_user.role != ROLE_PATIENT:
        raise ValueError("Привязка по полису доступна только для роли «Пациент».")

    policy_clean = policy_number.strip().replace(" ", "")
    if not (policy_clean.isdigit() and len(policy_clean) == 16):
        raise ValueError("Полис ОМС должен состоять ровно из 16 цифр.")

    patient = patient_repository.get_by_policy(policy_clean)
    if not patient:
        raise ValueError("Медицинская карта с таким полисом ОМС ещё не оформлена в поликлинике.")

    for existing_user in user_repository.get_all():
        if existing_user.patient_id == patient.id and existing_user.id != current_user.id:
            raise ValueError("Этот полис ОМС уже привязан к другому пользователю.")

    user_repository.update_patient_link(current_user.id, patient.id)
    return user_repository.get_by_id(current_user.id)


def create_staff_user(current_user: User, login: str, password: str, role: str) -> User:
    """Создаёт учётную запись врача или администратора с хэшированным паролем."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Недостаточно прав: управлять пользователями может только администратор.")

    if role not in (ROLE_DOCTOR, ROLE_ADMIN):
        raise ValueError("Допустимые роли сотрудников: doctor или admin.")

    login_clean = login.strip()
    if len(login_clean) < 3:
        raise ValueError("Логин должен содержать минимум 3 символа.")
    if len(password) < 4:
        raise ValueError("Пароль должен содержать минимум 4 символа.")

    if user_repository.get_by_login(login_clean):
        raise ValueError("Пользователь с таким логином уже существует.")

    password_hash = hash_password(password)
    user_id = user_repository.create(login_clean, password_hash, role, None)
    return user_repository.get_by_id(user_id)


def get_all_users(current_user: User) -> list[User]:
    """Возвращает список всех пользователей (только для администратора)."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Недостаточно прав для просмотра списка пользователей.")
    return user_repository.get_all()


def delete_user(current_user: User, target_user_id: int):
    """Удаляет пользователя по ID (только для администратора, нельзя удалить самого себя)."""
    if current_user.role != ROLE_ADMIN:
        raise ValueError("Недостаточно прав для удаления пользователей.")
    if current_user.id == target_user_id:
        raise ValueError("Нельзя удалить собственную учётную запись.")

    target = user_repository.get_by_id(target_user_id)
    if not target:
        raise ValueError(f"Пользователь с ID {target_user_id} не найден.")

    user_repository.delete(target_user_id)
