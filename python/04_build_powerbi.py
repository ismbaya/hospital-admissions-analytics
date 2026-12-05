"""
04_build_powerbi.py - write data/clean/dim_date.csv and generate powerbi/HospitalAdmissions.pbip.
Star schema: admissions (fact) -> dim_date. Set the DataFolder parameter to data/clean/ and Refresh.
"""
from pathlib import Path
import pandas as pd
import pbip_builder as pb

ROOT = Path(__file__).resolve().parents[1]
dates = pd.DataFrame({"date": pd.date_range("2019-01-01", "2024-12-31", freq="D")})
dates["year"] = dates.date.dt.year
dates["quarter"] = "Q" + dates.date.dt.quarter.astype(str)
dates["month_number"] = dates.date.dt.month
dates["month_name"] = dates.date.dt.strftime("%b")
dates["year_month"] = dates.date.dt.strftime("%Y-%m")
dates["weekday"] = dates.date.dt.strftime("%a")
dates["weekday_number"] = dates.date.dt.weekday + 1
dates["date"] = dates.date.dt.strftime("%Y-%m-%d")
dates.to_csv(ROOT / "data" / "clean" / "dim_date.csv", index=False)

T = "admissions"
fact_cols = [("admission_id", "string"), ("patient_key", "string"), ("hospital_key", "string"), ("age", "int64"),
             ("age_group", "string"), ("gender", "string"), ("blood_type", "string"), ("medical_condition", "string"),
             ("admission_type", "string"), ("insurance_provider", "string"), ("medication", "string"),
             ("test_results", "string"), ("abnormal_result", "string"), ("date_of_admission", "dateTime"),
             ("discharge_date", "dateTime"), ("length_of_stay_days", "int64"), ("stay_band", "string"),
             ("billing_amount", "double"), ("flag_negative_billing", "string")]
date_cols = [("date", "dateTime"), ("year", "int64"), ("quarter", "string"), ("month_number", "int64"),
             ("month_name", "string"), ("year_month", "string"), ("weekday", "string"), ("weekday_number", "int64")]
M = [
    ("Total Admissions", f"COUNTROWS({T})", "#,0", "Volume"),
    ("Patients", f"DISTINCTCOUNT({T}[patient_key])", "#,0", "Volume"),
    ("Admissions Last Year", "CALCULATE([Total Admissions], SAMEPERIODLASTYEAR(dim_date[date]))", "#,0", "Volume"),
    ("Admissions YoY %", "DIVIDE([Total Admissions] - [Admissions Last Year], [Admissions Last Year])", "0.0%", "Volume"),
    ("Emergency %", f'DIVIDE(CALCULATE([Total Admissions], {T}[admission_type] = "Emergency"), [Total Admissions])', "0.0%", "Volume"),
    ("Avg Length Of Stay", f"AVERAGE({T}[length_of_stay_days])", "0.0", "Care"),
    ("Abnormal Results %", f'DIVIDE(CALCULATE([Total Admissions], {T}[abnormal_result] = "Yes"), [Total Admissions])', "0.0%", "Care"),
    ("Total Billed", f"SUM({T}[billing_amount])", "$#,0", "Billing"),
    ("Avg Bill", f"AVERAGE({T}[billing_amount])", "$#,0", "Billing"),
    ("Billed YTD", "TOTALYTD([Total Billed], dim_date[date])", "$#,0", "Billing"),
    ("Negative Bills Flagged", f'CALCULATE([Total Admissions], {T}[flag_negative_billing] = "Yes")', "#,0", "Data quality"),
]
measures = [{"name": n, "dax": d, "format": f, "folder": g} for n, d, f, g in M]
c = lambda col, t=T: ("column", t, col)
m = lambda name: ("measure", name)
slicers = [
    {"type": "slicer", "pos": (20, 10, 300, 70), "title": "Year", "fields": {"Values": [c("year", "dim_date")]}},
    {"type": "slicer", "pos": (330, 10, 300, 70), "title": "Admission type", "fields": {"Values": [c("admission_type")]}},
    {"type": "slicer", "pos": (640, 10, 300, 70), "title": "Insurance provider", "fields": {"Values": [c("insurance_provider")]}},
    {"type": "slicer", "pos": (950, 10, 310, 70), "title": "Medical condition", "fields": {"Values": [c("medical_condition")]}},
]
pages = [
    {"name": "Admissions overview", "visuals": slicers + pb.kpi_row(
        ["Total Admissions", "Patients", "Avg Length Of Stay", "Avg Bill", "Emergency %", "Abnormal Results %"], y=90) + [
        {"type": "lineChart", "pos": (20, 215, 820, 245), "title": "Admissions per month",
         "fields": {"Category": [c("year_month", "dim_date")], "Y": [m("Total Admissions")]}},
        {"type": "donutChart", "pos": (850, 215, 410, 245), "title": "Admission type",
         "fields": {"Category": [c("admission_type")], "Y": [m("Total Admissions")]}},
        {"type": "clusteredBarChart", "pos": (20, 470, 620, 240), "title": "Admissions by medical condition",
         "fields": {"Category": [c("medical_condition")], "Y": [m("Total Admissions")]}, "sort": m("Total Admissions")},
        {"type": "clusteredColumnChart", "pos": (650, 470, 610, 240), "title": "Admissions by age group and gender",
         "fields": {"Category": [c("age_group")], "Series": [c("gender")], "Y": [m("Total Admissions")]}},
    ]},
    {"name": "Billing", "visuals": slicers + pb.kpi_row(
        ["Total Billed", "Avg Bill", "Billed YTD", "Admissions YoY %", "Negative Bills Flagged"], y=90) + [
        {"type": "clusteredColumnChart", "pos": (20, 215, 620, 260), "title": "Average bill by insurance provider",
         "fields": {"Category": [c("insurance_provider")], "Y": [m("Avg Bill")]}, "sort": m("Avg Bill")},
        {"type": "lineChart", "pos": (650, 215, 610, 260), "title": "Total billed by year",
         "fields": {"Category": [c("year", "dim_date")], "Y": [m("Total Billed")]}},
        {"type": "tableEx", "pos": (20, 485, 1240, 225), "title": "Condition summary",
         "fields": {"Values": [c("medical_condition"), m("Total Admissions"), m("Avg Length Of Stay"), m("Avg Bill"),
                               m("Total Billed"), m("Emergency %"), m("Abnormal Results %")]}},
    ]},
]
tables = [
    {"name": T, "csv": "admissions_clean.csv", "columns": fact_cols},
    {"name": "dim_date", "csv": "dim_date.csv", "columns": date_cols, "date_key": "date",
     "sort_by": {"month_name": "month_number", "weekday": "weekday_number"}},
]
pb.build(ROOT / "powerbi", "HospitalAdmissions", tables, measures, pages,
         relationships=[(T, "date_of_admission", "dim_date", "date")],
         data_folder=r"C:\PortfolioData\Documents\GitHub\hospital-admissions-analytics\data\clean" + "\\")
print("Power BI project written")
