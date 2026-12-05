"""03_build_excel.py - formula-driven Excel dashboard: excel/hospital_admissions_dashboard.xlsx"""
from pathlib import Path
import pandas as pd
from excel_dashboard import Dashboard

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "clean" / "admissions_clean.csv")
keep = ["admission_id", "patient_key", "age_group", "gender", "medical_condition", "admission_type",
        "insurance_provider", "medication", "test_results", "abnormal_result", "date_of_admission",
        "admission_year", "admission_month", "length_of_stay_days", "stay_band", "billing_amount"]
df = df[keep].copy()
df["admission_year"] = df["admission_year"].astype(str)        # text so the filter wildcard works
df["admission_month"] = df["admission_month"].str[:7]          # yyyy-mm

d = Dashboard("Hospital admissions and billing | five-year overview",
              f"{len(df):,} admissions, May 2019 to May 2024. Pseudonymised: no patient, doctor or hospital names. Bills in US dollars.",
              df, [("Year", "admission_year"), ("Admission type", "admission_type"), ("Insurance provider", "insurance_provider")])
d.kpis([
    ("Admissions", d.count(), "#,##0"),
    ("Average length of stay (days)", d.metric("avg", "length_of_stay_days"), "0.0"),
    ("Average bill (USD)", d.metric("avg", "billing_amount"), "$#,##0"),
    ("Total billed (USD m)", d.metric("sum", "billing_amount") + "/1000000", "$#,##0.0"),
    ("Emergency admissions", f'IFERROR({d.count(d.rng("admission_type") + ",\"Emergency\"")}/{d.count()},"")', "0.0%"),
    ("Abnormal test results", d.metric("pct", "abnormal_result"), "0.0%"),
])
months = sorted(df["admission_month"].unique())
d.summary("Admissions per month", "admission_month", months, [
    ("Admissions", "count", None, None, None, "#,##0")], chart="line")
conds = df["medical_condition"].value_counts().index.tolist()
d.summary("Admissions by medical condition", "medical_condition", conds, [
    ("Admissions", "count", None, None, None, "#,##0")], chart="bar", horizontal=True)
d.summary("Average bill by insurance provider (USD)", "insurance_provider", sorted(df.insurance_provider.unique()), [
    ("Average bill", "avg", "billing_amount", None, None, "$#,##0")], chart="bar", fmt_chart="$#,##0")
d.summary("Length of stay", "stay_band", ["0-3 days", "4-7 days", "8-14 days", "15-21 days", "22+ days"], [
    ("Admissions", "count", None, None, None, "#,##0")], chart="bar")
d.summary("Test results", "test_results", ["Normal", "Abnormal", "Inconclusive"], [
    ("Admissions", "count", None, None, None, "#,##0")], chart="doughnut")
d.summary("Admissions by age group", "age_group", ["0-17", "18-34", "35-49", "50-64", "65+"], [
    ("Admissions", "count", None, None, None, "#,##0"),
], chart="bar")
d.add_notes([
    ("Source", "Synthetic hospital admissions dataset (55,500 rows, Kaggle 'Healthcare Dataset'). The distributions are close to uniform, "
               "so the value here is the pipeline and the method, not the clinical findings."),
    ("Data protection", "Patient and doctor names, hospital names and room numbers were dropped in Python. Patients and hospitals carry salted-hash keys."),
    ("Cleaning", "534 exact duplicates removed after fixing name case; 106 negative bills kept but set to blank and flagged. See docs/data_quality_log.csv."),
    ("Average bill", "Mean billing amount per admission, excluding negative (invalid) bills."),
    ("Length of stay", "Discharge date minus admission date, in days."),
    ("Filters", "Yellow cells on the Dashboard are drop-downs; 'All' removes the filter."),
])
d.save(ROOT / "excel" / "hospital_admissions_dashboard.xlsx")
print("saved")
