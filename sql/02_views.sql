-- 02_views.sql

DROP VIEW IF EXISTS v_condition_summary;
CREATE VIEW v_condition_summary AS
SELECT medical_condition,
       COUNT(*)                                   AS admissions,
       ROUND(AVG(length_of_stay_days), 1)         AS avg_length_of_stay,
       ROUND(AVG(billing_amount), 0)              AS avg_bill,
       ROUND(SUM(billing_amount), 0)              AS total_billed,
       ROUND(100.0 * SUM(CASE WHEN admission_type = 'Emergency' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_emergency,
       ROUND(100.0 * SUM(CASE WHEN abnormal_result = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_abnormal
FROM admissions
GROUP BY medical_condition;

DROP VIEW IF EXISTS v_monthly_admissions;
CREATE VIEW v_monthly_admissions AS
SELECT admission_month,
       COUNT(*)                            AS admissions,
       ROUND(SUM(billing_amount), 0)       AS total_billed,
       ROUND(AVG(length_of_stay_days), 2)  AS avg_length_of_stay
FROM admissions
GROUP BY admission_month;

-- Patients admitted more than once (linked by pseudonymous key)
DROP VIEW IF EXISTS v_patient_admissions;
CREATE VIEW v_patient_admissions AS
SELECT admission_id, patient_key, medical_condition, date_of_admission, discharge_date,
       ROW_NUMBER() OVER (PARTITION BY patient_key ORDER BY date_of_admission) AS admission_seq,
       LAG(discharge_date) OVER (PARTITION BY patient_key ORDER BY date_of_admission) AS previous_discharge
FROM admissions;
