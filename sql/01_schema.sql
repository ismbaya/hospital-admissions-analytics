-- 01_schema.sql
-- Hospital admissions fact table (pseudonymised). SQLite and PostgreSQL.
-- In PostgreSQL change the date columns to DATE and billing to NUMERIC(12,2).

DROP TABLE IF EXISTS admissions;

CREATE TABLE admissions (
    admission_id          VARCHAR(10) PRIMARY KEY,
    patient_key           VARCHAR(14) NOT NULL,
    hospital_key          VARCHAR(14) NOT NULL,
    age                   INTEGER CHECK (age BETWEEN 0 AND 120),
    age_group             VARCHAR(6),
    gender                VARCHAR(6),
    blood_type            VARCHAR(3),
    medical_condition     VARCHAR(20),
    admission_type        VARCHAR(10),
    insurance_provider    VARCHAR(30),
    medication            VARCHAR(20),
    test_results          VARCHAR(15),
    abnormal_result       VARCHAR(3),
    date_of_admission     TEXT NOT NULL,      -- ISO yyyy-mm-dd
    discharge_date        TEXT NOT NULL,
    admission_year        INTEGER,
    admission_month       TEXT,
    length_of_stay_days   INTEGER CHECK (length_of_stay_days >= 0),
    stay_band             VARCHAR(12),
    billing_amount        REAL,               -- NULL where the raw bill was negative
    billing_amount_raw    REAL,
    flag_negative_billing VARCHAR(3)
);

CREATE INDEX idx_adm_condition ON admissions (medical_condition);
CREATE INDEX idx_adm_month ON admissions (admission_month);
CREATE INDEX idx_adm_patient ON admissions (patient_key, date_of_admission);
