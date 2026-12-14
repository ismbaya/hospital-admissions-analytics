# Hospital admissions and billing analytics

A five-year view of 55,500 hospital admissions (May 2019 to May 2024): volumes, length of stay, billing by insurer and condition, and repeat admissions. The project shows the full route from a messy file with personal data to a pseudonymised model in SQL, an Excel dashboard and a Power BI star schema with time intelligence.

![Excel dashboard](docs/images/excel_dashboard.png)

## What the data says

- 54,966 admissions remain after cleaning, for 48,896 distinct patients.
- The average stay is 15.5 days and the average bill is $25,595. One admission in three is an emergency.
- Admissions held steady at about 11,000 a year from 2020 to 2023.
- Only 45 readmissions happened within 30 days of a previous discharge, out of 6,070 repeat admissions.

One honest caveat: this is a synthetic dataset, and almost every split (condition, insurer, blood type, test result) is close to uniform. The value of the project is the method, not the clinical findings, and I say so in the dashboards.

## Cleaning and data protection

`python/01_clean.py` logs each step to `docs/data_quality_log.csv`.

- Names came in random case ("LesLie TErRy"), which hid 534 exact duplicates. Fixing the case first exposed them and they were removed.
- 106 bills were negative. They stay in the data but the billing figure is set to blank and flagged, so they do not pull the averages down.
- Patient names, doctor names, hospital names and room numbers are dropped. Patients and hospitals get salted SHA-256 keys, so repeat admissions can still be linked without anyone being named. The raw file is not published.
- Length of stay, age group, stay band and month fields are derived for analysis.

## Power BI dashboard

The report is in [`powerbi/HospitalAdmissions.pbix`](powerbi/HospitalAdmissions.pbix) (also saved as a Power BI project, `.pbip`, in the same folder).

**Admissions overview**

![Admissions overview](powerbi/screens/page1-admissions-overview.png)

**Billing**

![Billing](powerbi/screens/page2-billing.png)

To refresh, open the .pbix, go to Transform data > Edit parameters, and set DataFolder to the data\clean folder wherever you cloned this repo, ending with a backslash. It ships set to `C:\PortfolioData\hospital-admissions-analytics\data\clean\`.

## How it is built

| Step | Tool | Files |
|---|---|---|
| Clean and pseudonymise | Python (pandas, hashlib) | `python/01_clean.py` |
| Query | SQL (SQLite, PostgreSQL-compatible) | `sql/01_schema.sql`, `sql/02_views.sql`, `sql/03_analysis_queries.sql` |
| Visualise | Excel | `excel/hospital_admissions_dashboard.xlsx` |
| Visualise | Power BI | `powerbi/HospitalAdmissions.pbip` |

The SQL uses window functions for year-on-year change, a three-month rolling average, insurer ranking, and `LAG` over the pseudonymous patient key to find readmissions within 30 days.

The Excel dashboard runs on 55,000 rows with year, admission type and insurer filters. The Power BI project is a star schema (admissions fact plus a date dimension marked as a date table) with 11 DAX measures including year-on-year change and billing year to date.

To open the Power BI project: open the `.pbip` file in Power BI Desktop, set the `DataFolder` parameter to your local `data\clean\` folder ending with a backslash, then Refresh.

## Run it yourself

1. Download `healthcare_dataset.csv` from the Kaggle "Healthcare Dataset" page and save it to `data/raw/`.
2. Then:

```bash
pip install -r requirements.txt
python run_all.py
```

## How AI was used

I used Claude to draft parts of the Python and SQL, and checked every headline figure against the SQL results. Names were removed in code before any output was produced.

## Author

Simon Mbaya James, MEAL and data analyst. [LinkedIn](https://www.linkedin.com/in/ismbaya) | [Portfolio](https://linktr.ee/ismbaya)
