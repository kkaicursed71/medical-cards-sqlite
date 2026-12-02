-- Все SQL-запросы для приложения «Учёт медицинских карт пациентов»
-- Используются только в модуле инициализации БД и в слое репозиториев (repositories/).

-- ==================== 1. СОЗДАНИЕ ТАБЛИЦ (CREATE TABLE) ====================

-- [create_patients_table]
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    birth_date TEXT NOT NULL,
    policy_number TEXT UNIQUE NOT NULL,
    phone TEXT DEFAULT ''
);

-- [create_medical_cards_table]
CREATE TABLE IF NOT EXISTS medical_cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER UNIQUE NOT NULL,
    card_number TEXT UNIQUE NOT NULL,
    diagnosis TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
);

-- [create_doctors_table]
CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    specialty TEXT NOT NULL,
    cabinet TEXT NOT NULL
);

-- [create_visits_table]
CREATE TABLE IF NOT EXISTS visits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_id INTEGER NOT NULL,
    doctor_id INTEGER NOT NULL,
    visit_date TEXT NOT NULL,
    notes TEXT NOT NULL,
    FOREIGN KEY (card_id) REFERENCES medical_cards(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id) REFERENCES doctors(id)
);

-- [create_users_table]
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    login TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    patient_id INTEGER UNIQUE DEFAULT NULL,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE SET NULL
);

-- ==================== 2. ТЕСТОВЫЕ ЗАПИСИ (INSERT INTO) ====================

-- [count_patients]
SELECT COUNT(*) FROM patients;

-- [count_doctors]
SELECT COUNT(*) FROM doctors;

-- [count_visits]
SELECT COUNT(*) FROM visits;

-- [count_users]
SELECT COUNT(*) FROM users;

-- [seed_patients]
INSERT INTO patients (id, full_name, birth_date, policy_number, phone) VALUES
    (1, 'Иванов Алексей Сергеевич', '14.03.1988', '7745120983451201', '+7 (916) 245-18-90'),
    (2, 'Смирнова Елена Викторовна', '27.09.1995', '7745120983451202', '+7 (925) 412-67-33'),
    (3, 'Кузнецов Дмитрий Андреевич', '05.11.1976', '7745120983451203', '+7 (903) 881-04-15'),
    (4, 'Соколова Мария Олеговна', '19.06.2002', '7745120983451204', '+7 (985) 309-52-41'),
    (5, 'Морозов Павел Игоревич', '30.01.1991', '7745120983451205', '+7 (910) 674-29-08');

-- [seed_medical_cards]
INSERT INTO medical_cards (id, patient_id, card_number, diagnosis, created_at) VALUES
    (1, 1, 'МК-2026-001', 'ОРВИ, острый ринофарингит', '01.12.2026 09:00'),
    (2, 2, 'МК-2026-002', 'Вегетососудистая дистония, плановый осмотр', '01.12.2026 09:15'),
    (3, 3, 'МК-2026-003', 'Гипертоническая болезнь I стадии', '01.12.2026 09:30'),
    (4, 4, 'МК-2026-004', 'Сезонный аллергический ринит', '01.12.2026 09:45'),
    (5, 5, 'МК-2026-005', 'Остеохондроз грудного отдела позвоночника', '01.12.2026 10:00');

-- [seed_doctors]
INSERT INTO doctors (id, full_name, specialty, cabinet) VALUES
    (1, 'Петрова Ольга Николаевна', 'Терапевт', '204'),
    (2, 'Волков Сергей Павлович', 'Кардиолог', '312'),
    (3, 'Зайцева Анна Игоревна', 'Невролог', '118'),
    (4, 'Орлов Максим Денисович', 'Аллерголог', '209');

-- [seed_visits]
INSERT INTO visits (card_id, doctor_id, visit_date, notes) VALUES
    (1, 1, '20.11.2026', 'Первичный осмотр, назначено обильное питьё и жаропонижающее'),
    (1, 1, '27.11.2026', 'Повторный приём, состояние улучшилось, выписка'),
    (2, 3, '22.11.2026', 'Плановый осмотр невролога, рекомендован режим сна'),
    (3, 2, '25.11.2026', 'Контроль давления, скорректирована дозировка препаратов'),
    (4, 4, '28.11.2026', 'Проведены аллергопробы, назначены антигистаминные средства'),
    (5, 3, '30.11.2026', 'Назначен курс ЛФК и массажа спины');

-- [seed_users]
-- Исходные пароли тестовых ролей: admin -> admin123, doctor -> doc123, ivanov -> pass123
INSERT INTO users (login, password, role, patient_id) VALUES
    ('admin', 'pbkdf2_sha256$ace835226bb5fefdc1c0786f565ee29f$ffe836ab01fa7c64a6dbfbc6527ccc70138001f082f01a047caeebf72c17a8d4', 'admin', NULL),
    ('doctor', 'pbkdf2_sha256$0f6798b31d6e36344a7314ad2c2848fc$4e11867ef58c7bd5d12f4d5c2b7d4789deafc80ea599e4b787fb4e87e96c2463', 'doctor', NULL),
    ('ivanov', 'pbkdf2_sha256$3e4a36286d0c3d4902aba5f49f19e245$5c9c89e6770822af6fe8e693d0e1bde0e52b7af11dd177c65b103b0c9c6ea9c7', 'patient', 1);

-- ==================== 3. ЗАПРОСЫ РЕПОЗИТОРИЯ ПАЦИЕНТОВ (patients) ====================

-- [patient_create]
INSERT INTO patients (full_name, birth_date, policy_number, phone)
VALUES (?, ?, ?, ?);

-- [patient_get_by_id]
SELECT id, full_name, birth_date, policy_number, phone
FROM patients
WHERE id = ?;

-- [patient_get_by_policy]
SELECT id, full_name, birth_date, policy_number, phone
FROM patients
WHERE policy_number = ?;

-- [patient_get_all]
SELECT id, full_name, birth_date, policy_number, phone
FROM patients
ORDER BY id ASC;

-- [patient_update]
UPDATE patients
SET full_name = ?, birth_date = ?, policy_number = ?, phone = ?
WHERE id = ?;

-- [patient_delete]
DELETE FROM patients WHERE id = ?;

-- ==================== 4. ЗАПРОСЫ РЕПОЗИТОРИЯ МЕДКАРТ (medical_cards) ====================

-- [card_create]
INSERT INTO medical_cards (patient_id, card_number, diagnosis, created_at)
VALUES (?, ?, ?, ?);

-- [card_get_by_id]
SELECT
    mc.id,
    mc.patient_id,
    mc.card_number,
    mc.diagnosis,
    mc.created_at,
    p.full_name,
    p.birth_date,
    p.policy_number,
    p.phone
FROM medical_cards mc
JOIN patients p ON p.id = mc.patient_id
WHERE mc.id = ?;

-- [card_get_by_patient_id]
SELECT
    mc.id,
    mc.patient_id,
    mc.card_number,
    mc.diagnosis,
    mc.created_at,
    p.full_name,
    p.birth_date,
    p.policy_number,
    p.phone
FROM medical_cards mc
JOIN patients p ON p.id = mc.patient_id
WHERE mc.patient_id = ?;

-- [card_get_by_number]
SELECT
    mc.id,
    mc.patient_id,
    mc.card_number,
    mc.diagnosis,
    mc.created_at,
    p.full_name,
    p.birth_date,
    p.policy_number,
    p.phone
FROM medical_cards mc
JOIN patients p ON p.id = mc.patient_id
WHERE LOWER(mc.card_number) = LOWER(?);

-- [card_get_all]
SELECT
    mc.id,
    mc.patient_id,
    mc.card_number,
    mc.diagnosis,
    mc.created_at,
    p.full_name,
    p.birth_date,
    p.policy_number,
    p.phone
FROM medical_cards mc
JOIN patients p ON p.id = mc.patient_id
ORDER BY mc.id ASC;

-- [card_search]
SELECT
    mc.id,
    mc.patient_id,
    mc.card_number,
    mc.diagnosis,
    mc.created_at,
    p.full_name,
    p.birth_date,
    p.policy_number,
    p.phone
FROM medical_cards mc
JOIN patients p ON p.id = mc.patient_id
WHERE LOWER(p.full_name) LIKE LOWER(?)
   OR LOWER(mc.card_number) LIKE LOWER(?)
   OR p.policy_number LIKE ?
   OR LOWER(mc.diagnosis) LIKE LOWER(?)
ORDER BY mc.id ASC;

-- [card_update_diagnosis]
UPDATE medical_cards
SET diagnosis = ?
WHERE id = ?;

-- [card_delete]
DELETE FROM medical_cards WHERE id = ?;

-- [card_export_with_relations]
SELECT
    mc.id,
    mc.card_number,
    mc.diagnosis,
    mc.created_at,
    p.id AS patient_id,
    p.full_name AS patient_full_name,
    p.birth_date AS patient_birth_date,
    p.policy_number AS patient_policy_number,
    p.phone AS patient_phone,
    v.id AS visit_id,
    v.visit_date AS visit_date,
    d.full_name AS doctor_name,
    d.specialty AS doctor_specialty,
    v.notes AS visit_notes
FROM medical_cards mc
JOIN patients p ON p.id = mc.patient_id
LEFT JOIN visits v ON v.card_id = mc.id
LEFT JOIN doctors d ON d.id = v.doctor_id
ORDER BY mc.id ASC, v.id ASC;

-- ==================== 5. ЗАПРОСЫ РЕПОЗИТОРИЯ ВРАЧЕЙ (doctors) ====================

-- [doctor_create]
INSERT INTO doctors (full_name, specialty, cabinet)
VALUES (?, ?, ?);

-- [doctor_get_by_id]
SELECT id, full_name, specialty, cabinet
FROM doctors
WHERE id = ?;

-- [doctor_get_all]
SELECT id, full_name, specialty, cabinet
FROM doctors
ORDER BY id ASC;

-- [doctor_update]
UPDATE doctors
SET full_name = ?, specialty = ?, cabinet = ?
WHERE id = ?;

-- [doctor_delete]
DELETE FROM doctors WHERE id = ?;

-- ==================== 6. ЗАПРОСЫ РЕПОЗИТОРИЯ ПРИЁМОВ (visits) ====================

-- [visit_create]
INSERT INTO visits (card_id, doctor_id, visit_date, notes)
VALUES (?, ?, ?, ?);

-- [visit_get_by_id]
SELECT
    v.id,
    v.card_id,
    v.doctor_id,
    v.visit_date,
    v.notes,
    mc.card_number,
    p.full_name,
    d.full_name,
    d.specialty,
    d.cabinet
FROM visits v
JOIN medical_cards mc ON mc.id = v.card_id
JOIN patients p ON p.id = mc.patient_id
JOIN doctors d ON d.id = v.doctor_id
WHERE v.id = ?;

-- [visit_get_all]
SELECT
    v.id,
    v.card_id,
    v.doctor_id,
    v.visit_date,
    v.notes,
    mc.card_number,
    p.full_name,
    d.full_name,
    d.specialty,
    d.cabinet
FROM visits v
JOIN medical_cards mc ON mc.id = v.card_id
JOIN patients p ON p.id = mc.patient_id
JOIN doctors d ON d.id = v.doctor_id
ORDER BY v.id ASC;

-- [visit_get_by_card_id]
SELECT
    v.id,
    v.card_id,
    v.doctor_id,
    v.visit_date,
    v.notes,
    mc.card_number,
    p.full_name,
    d.full_name,
    d.specialty,
    d.cabinet
FROM visits v
JOIN medical_cards mc ON mc.id = v.card_id
JOIN patients p ON p.id = mc.patient_id
JOIN doctors d ON d.id = v.doctor_id
WHERE v.card_id = ?
ORDER BY v.id ASC;

-- [visit_get_by_doctor_id]
SELECT
    v.id,
    v.card_id,
    v.doctor_id,
    v.visit_date,
    v.notes,
    mc.card_number,
    p.full_name,
    d.full_name,
    d.specialty,
    d.cabinet
FROM visits v
JOIN medical_cards mc ON mc.id = v.card_id
JOIN patients p ON p.id = mc.patient_id
JOIN doctors d ON d.id = v.doctor_id
WHERE v.doctor_id = ?
ORDER BY v.id ASC;

-- [visit_update_notes]
UPDATE visits
SET notes = ?
WHERE id = ?;

-- [visit_delete]
DELETE FROM visits WHERE id = ?;

-- ==================== 7. ЗАПРОСЫ РЕПОЗИТОРИЯ ПОЛЬЗОВАТЕЛЕЙ (users) ====================

-- [user_create]
INSERT INTO users (login, password, role, patient_id)
VALUES (?, ?, ?, ?);

-- [user_get_by_id]
SELECT id, login, password, role, patient_id
FROM users
WHERE id = ?;

-- [user_get_by_login]
SELECT id, login, password, role, patient_id
FROM users
WHERE LOWER(login) = LOWER(?);

-- [user_get_all]
SELECT id, login, password, role, patient_id
FROM users
ORDER BY id ASC;

-- [user_update_patient_link]
UPDATE users
SET patient_id = ?
WHERE id = ?;

-- [user_update_password]
UPDATE users
SET password = ?
WHERE id = ?;

-- [user_delete]
DELETE FROM users WHERE id = ?;
