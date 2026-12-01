-- Все SQL-запросы для приложения «Учёт медицинских карт пациентов»
-- Каждый запрос начинается с метки вида: -- [имя_запроса]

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

-- ==================== 2. ТЕСТОВЫЕ ЗАПИСИ (INSERT INTO) ====================

-- [count_patients]
SELECT COUNT(*) FROM patients;

-- [count_doctors]
SELECT COUNT(*) FROM doctors;

-- [count_visits]
SELECT COUNT(*) FROM visits;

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

-- ==================== 3. РАБОЧИЕ ЗАПРОСЫ ПРИЛОЖЕНИЯ ====================

-- [get_all_cards]
SELECT
    p.id AS id,
    mc.id AS card_id,
    mc.card_number,
    p.full_name,
    p.birth_date,
    p.policy_number,
    mc.diagnosis,
    p.phone,
    mc.created_at
FROM patients p
JOIN medical_cards mc ON mc.patient_id = p.id
ORDER BY p.id ASC;

-- [add_patient]
INSERT INTO patients (full_name, birth_date, policy_number, phone)
VALUES (?, ?, ?, ?);

-- [add_medical_card]
INSERT INTO medical_cards (patient_id, card_number, diagnosis, created_at)
VALUES (?, ?, ?, ?);

-- [search_cards]
SELECT
    p.id AS id,
    mc.id AS card_id,
    mc.card_number,
    p.full_name,
    p.birth_date,
    p.policy_number,
    mc.diagnosis,
    p.phone,
    mc.created_at
FROM patients p
JOIN medical_cards mc ON mc.patient_id = p.id
WHERE LOWER(p.full_name) LIKE LOWER(?)
   OR LOWER(mc.card_number) LIKE LOWER(?)
   OR p.policy_number LIKE ?
   OR LOWER(mc.diagnosis) LIKE LOWER(?)
ORDER BY p.id ASC;

-- [get_patient_by_id]
SELECT
    p.id AS id,
    mc.id AS card_id,
    mc.card_number,
    p.full_name,
    p.birth_date,
    p.policy_number,
    mc.diagnosis,
    p.phone,
    mc.created_at
FROM patients p
JOIN medical_cards mc ON mc.patient_id = p.id
WHERE p.id = ?;

-- [update_diagnosis]
UPDATE medical_cards SET diagnosis = ? WHERE patient_id = ?;

-- [update_phone]
UPDATE patients SET phone = ? WHERE id = ?;

-- [delete_patient]
DELETE FROM patients WHERE id = ?;

-- [get_all_doctors]
SELECT id, full_name, specialty, cabinet
FROM doctors
ORDER BY id ASC;

-- [get_doctor_by_id]
SELECT id, full_name, specialty, cabinet
FROM doctors
WHERE id = ?;

-- [get_visits_by_patient]
SELECT
    v.id,
    v.visit_date,
    d.full_name AS doctor_name,
    d.specialty,
    d.cabinet,
    v.notes
FROM visits v
JOIN medical_cards mc ON mc.id = v.card_id
JOIN doctors d ON d.id = v.doctor_id
WHERE mc.patient_id = ?
ORDER BY v.id ASC;

-- [add_visit]
INSERT INTO visits (card_id, doctor_id, visit_date, notes)
VALUES (?, ?, ?, ?);
