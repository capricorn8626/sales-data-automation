# Automated Sales Data Processing & Reporting System

## 1. Project Overview
Automated Sales Data Processing & Reporting System is a production-ready pipeline that ingests daily sales CSV files, cleans and validates data, calculates revenue metrics, persists results in PostgreSQL, and generates Excel reports. The solution includes logging, retries, configuration management, CLI tooling, and a lightweight GUI for non-technical users.

## 2. Problem Statement
Sales teams frequently receive raw CSV exports that require manual cleanup and reporting. This process is slow, error-prone, and difficult to scale. The project automates ingestion, quality checks, metric computation, and reporting so stakeholders receive consistent, reliable insights on a daily schedule.

## 3. Features
- Data ingestion from CSV with chunked loading for large files
- Data cleaning: duplicates, missing values, type normalization
- Revenue calculations and daily/product aggregates
- PostgreSQL persistence with batch inserts and retry logic
- Excel reporting with formatted sheets
- Configurable settings via config.yaml and .env
- CLI with subcommands and flags
- GUI for CSV selection and report export
- Structured logging and error handling

## 4. System Architecture
```
CSV Input -> Load & Validate -> Clean & Normalize -> Process Metrics
			 -> PostgreSQL (Upsert) -> Excel Report -> Email Delivery
```

## 5. Technologies Used
- Python 3
- pandas, openpyxl
- psycopg2 (PostgreSQL)
- schedule, python-dotenv, PyYAML
- pytest
- tkinter (GUI)

## 6. Folder Structure
```
sales-data-automation/
|-- data/
|-- database/
|-- logs/
|-- reports/
|-- scripts/
|-- tests/
|-- config.yaml
|-- main.py
|-- requirements.txt
|-- README.md
```

## 7. Installation Guide
1. Create and activate a virtual environment.
2. Install dependencies:
	```
	pip install -r requirements.txt
	```
3. Create a PostgreSQL database (default name: sales).
4. Review config.yaml for defaults.
5. Configure environment variables in .env (DB credentials, SMTP, file paths).

## 8. Usage Instructions
Run full pipeline:
```
python main.py run --file data/your_file.csv
```

Skip DB insert:
```
python main.py run --skip-db
```

Skip email delivery:
```
python main.py run --skip-email
```

Send report only:
```
python main.py send-email --report-path reports/sales_report.xlsx
```

Launch GUI:
```
python main.py gui
```

Run scheduled job:
```
python scripts/scheduler.py
```

Performance tuning:
- Adjust DB_BATCH_SIZE and CSV_CHUNK_SIZE for large files.
- PERF_WARN_SECONDS logs a warning when a run exceeds the target duration.

## 9. Example Output
Sample log output:
```
INFO sales_pipeline - Loaded CSV file: data/sales_dataset_10000.csv (rows=10000)
INFO sales_pipeline - Cleaned data rows: 10000
INFO sales_pipeline - Processed 10000 rows (total_revenue=5531202.32)
INFO sales_pipeline - Inserted 10000 rows into sales
INFO sales_pipeline - Report exported to reports/sales_report.xlsx
```

Generated Excel report:
- Revenue per Product
- Daily Revenue
- Summary Metrics

## 10. Future Improvements
- Add data validation rules with great expectations
- Incremental loads with change tracking
- Containerized deployment with Docker
- Centralized secrets management
- BI dashboard integration (Power BI / Tableau)
