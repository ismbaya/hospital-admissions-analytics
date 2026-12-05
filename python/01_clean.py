"""
01_clean.py - clean and anonymise the hospital admissions dataset.

Input : data/raw/healthcare_dataset.csv (55,500 synthetic admissions; not committed,
        see README for the download link)
Output: data/clean/admissions_clean.csv, docs/data_quality_log.csv

Personal data: patient names and doctor names are dropped before anything is saved.
Patients and hospitals get stable pseudonymous keys (salted hash), so records can be
linked without exposing who they are.
"""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
(ROOT / "data" / "clean").mkdir(parents=True, exist_ok=True)
SALT = "change-this-salt-locally"

raw = pd.read_csv(ROOT / "data" / "raw" / "healthcare_dataset.csv")
log = [("Rows in raw file", len(raw), "")]
df = raw.copy()
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# 1. Messy text: names arrive in random case ("LesLie TErRy"); fix before matching duplicates
df["name"] = df["name"].str.strip().str.title()
for c in ["gender", "blood_type", "medical_condition", "hospital", "insurance_provider",
          "admission_type", "medication", "test_results", "doctor"]:
    df[c] = df[c].astype(str).str.strip()

# 2. Duplicates: same patient, admission date and all other fields
dup = df.duplicated()
log.append(("Exact duplicate rows removed (after fixing name case)", int(dup.sum()), "Dropped"))
df = df[~dup].copy()

# 3. Dates and length of stay
df["date_of_admission"] = pd.to_datetime(df["date_of_admission"], errors="coerce")
df["discharge_date"] = pd.to_datetime(df["discharge_date"], errors="coerce")
df["length_of_stay_days"] = (df["discharge_date"] - df["date_of_admission"]).dt.days
bad_dates = df["length_of_stay_days"].isna() | (df["length_of_stay_days"] < 0)
log.append(("Missing dates or discharge before admission", int(bad_dates.sum()), "Flagged"))

# 4. Billing: negative bills are not valid charges (likely refunds or entry errors)
neg = df["billing_amount"] < 0
log.append(("Negative billing amount", int(neg.sum()), "Kept, billing set to missing, flagged"))
df["flag_negative_billing"] = np.where(neg, "Yes", "No")
df["billing_amount_raw"] = df["billing_amount"].round(2)
df.loc[neg, "billing_amount"] = np.nan
df["billing_amount"] = df["billing_amount"].round(2)

# 5. Pseudonymise and drop direct identifiers
key = lambda s: hashlib.sha256((SALT + s).encode()).hexdigest()[:10].upper()
df["patient_key"] = ("P-" + (df["name"] + "|" + df["gender"] + "|" + df["blood_type"]).map(key))
df["hospital_key"] = "H-" + df["hospital"].map(key)
df = df.drop(columns=["name", "doctor", "hospital", "room_number"])
log.append(("Direct identifiers dropped", 0, "name, doctor, hospital name, room number"))

# 6. Derived fields
df["admission_id"] = [f"ADM{i:06d}" for i in range(1, len(df) + 1)]
df["admission_year"] = df["date_of_admission"].dt.year
df["admission_month"] = df["date_of_admission"].dt.to_period("M").dt.to_timestamp()
df["age_group"] = pd.cut(df["age"], [0, 17, 34, 49, 64, 120],
                         labels=["0-17", "18-34", "35-49", "50-64", "65+"]).astype(str)
df["stay_band"] = pd.cut(df["length_of_stay_days"], [-1, 3, 7, 14, 21, 365],
                         labels=["0-3 days", "4-7 days", "8-14 days", "15-21 days", "22+ days"]).astype(str)
df["abnormal_result"] = np.where(df["test_results"] == "Abnormal", "Yes", "No")

cols = ["admission_id", "patient_key", "hospital_key", "age", "age_group", "gender", "blood_type",
        "medical_condition", "admission_type", "insurance_provider", "medication", "test_results",
        "abnormal_result", "date_of_admission", "discharge_date", "admission_year", "admission_month",
        "length_of_stay_days", "stay_band", "billing_amount", "billing_amount_raw", "flag_negative_billing"]
df = df[cols]
for c in ["date_of_admission", "discharge_date", "admission_month"]:
    df[c] = df[c].dt.strftime("%Y-%m-%d")
df.to_csv(ROOT / "data" / "clean" / "admissions_clean.csv", index=False)
log.append(("Rows in clean file", len(df), ""))
pd.DataFrame(log, columns=["check", "records", "action"]).to_csv(ROOT / "docs" / "data_quality_log.csv", index=False)
print(pd.DataFrame(log, columns=["check", "records", "action"]).to_string(index=False))
