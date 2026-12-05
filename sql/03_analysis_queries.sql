-- 03_analysis_queries.sql  (named queries -> outputs/sql_results/)

-- name: headline_kpis
SELECT COUNT(*) AS admissions,
       COUNT(DISTINCT patient_key) AS patients,
       ROUND(AVG(length_of_stay_days), 1) AS avg_length_of_stay,
       ROUND(AVG(billing_amount), 0) AS avg_bill,
       ROUND(SUM(billing_amount), 0) AS total_billed,
       ROUND(100.0 * SUM(CASE WHEN admission_type = 'Emergency' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_emergency,
       ROUND(100.0 * SUM(CASE WHEN abnormal_result = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_abnormal
FROM admissions;

-- name: condition_summary
SELECT * FROM v_condition_summary ORDER BY admissions DESC;

-- name: yearly_trend_with_growth
-- Full years only (2020-2023); window function for year-on-year change.
SELECT admission_year, admissions, total_billed,
       ROUND(100.0 * (admissions - LAG(admissions) OVER (ORDER BY admission_year))
             / LAG(admissions) OVER (ORDER BY admission_year), 1) AS pct_change_admissions
FROM (SELECT admission_year, COUNT(*) AS admissions, ROUND(SUM(billing_amount), 0) AS total_billed
      FROM admissions WHERE admission_year BETWEEN 2020 AND 2023 GROUP BY admission_year) y
ORDER BY admission_year;

-- name: monthly_admissions_rolling
SELECT admission_month, admissions,
       ROUND(AVG(admissions) OVER (ORDER BY admission_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS rolling_3m_avg
FROM v_monthly_admissions
ORDER BY admission_month;

-- name: insurer_billing
SELECT insurance_provider, COUNT(*) AS admissions,
       ROUND(AVG(billing_amount), 0) AS avg_bill,
       ROUND(SUM(billing_amount), 0) AS total_billed,
       RANK() OVER (ORDER BY SUM(billing_amount) DESC) AS rank_by_total
FROM admissions
GROUP BY insurance_provider;

-- name: condition_by_age_group
SELECT medical_condition, age_group, COUNT(*) AS admissions
FROM admissions
GROUP BY medical_condition, age_group
ORDER BY medical_condition, age_group;

-- name: admission_type_mix
SELECT admission_type, COUNT(*) AS admissions,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct,
       ROUND(AVG(length_of_stay_days), 1) AS avg_length_of_stay
FROM admissions
GROUP BY admission_type;

-- name: readmissions_within_30_days
-- Readmission = new admission within 30 days of the previous discharge for the same patient key.
-- julianday() is SQLite; in PostgreSQL use (date_of_admission::date - previous_discharge::date).
SELECT medical_condition,
       COUNT(*) AS repeat_admissions,
       SUM(CASE WHEN julianday(date_of_admission) - julianday(previous_discharge) BETWEEN 0 AND 30 THEN 1 ELSE 0 END) AS within_30_days
FROM v_patient_admissions
WHERE admission_seq > 1
GROUP BY medical_condition
ORDER BY within_30_days DESC;

-- name: data_quality_checks
SELECT 'Negative bills (excluded from billing)' AS check_name, COUNT(*) AS records FROM admissions WHERE flag_negative_billing = 'Yes'
UNION ALL SELECT 'Missing billing', COUNT(*) FROM admissions WHERE billing_amount IS NULL
UNION ALL SELECT 'Discharge before admission', COUNT(*) FROM admissions WHERE discharge_date < date_of_admission
UNION ALL SELECT 'Duplicate admission IDs', COUNT(*) - COUNT(DISTINCT admission_id) FROM admissions;
