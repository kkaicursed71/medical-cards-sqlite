-- Все SQL-запросы для приложения «Учёт медицинских карт пациентов»
-- Каждый запрос начинается с метки вида: -- [имя_запроса]

-- [create_table]
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_number TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    birth_date TEXT NOT NULL,
    policy_number TEXT UNIQUE NOT NULL,
    diagnosis TEXT NOT NULL,
    phone TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

-- [count_patients]
SELECT COUNT(*) FROM patients;

-- [get_all_patients]
SELECT * FROM patients ORDER BY id ASC;

-- [add_patient]
INSERT INTO patients
    (card_number, full_name, birth_date, policy_number, diagnosis, phone, created_at)
VALUES (?, ?, ?, ?, ?, ?, ?);

-- [search_patients]
SELECT * FROM patients
WHERE LOWER(full_name) LIKE LOWER(?)
   OR LOWER(card_number) LIKE LOWER(?)
   OR policy_number LIKE ?
   OR LOWER(diagnosis) LIKE LOWER(?)
ORDER BY id ASC;

-- [get_patient_by_id]
SELECT * FROM patients WHERE id = ?;

-- [update_diagnosis]
UPDATE patients SET diagnosis = ? WHERE id = ?;

-- [update_phone]
UPDATE patients SET phone = ? WHERE id = ?;

-- [delete_patient]
DELETE FROM patients WHERE id = ?;
