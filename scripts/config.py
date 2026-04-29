from __future__ import annotations

import os
from pathlib import Path

import yaml

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = Path(os.getenv("CONFIG_FILE", BASE_DIR / "config.yaml"))


def _load_yaml_config() -> dict:
    if not CONFIG_FILE.exists():
        return {}
    try:
        data = yaml.safe_load(CONFIG_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


_CONFIG = _load_yaml_config()


def _get(section: str, key: str, default):
    return _CONFIG.get(section, {}).get(key, default)


DATA_DIR = BASE_DIR / _get("paths", "data_dir", "data")
REPORTS_DIR = BASE_DIR / _get("paths", "reports_dir", "reports")
LOGS_DIR = BASE_DIR / _get("paths", "logs_dir", "logs")
SCHEMA_FILE = BASE_DIR / _get("paths", "schema_file", "database/sales_schema.sql")
REPORT_PATH = BASE_DIR / _get("paths", "report_path", "reports/sales_report.xlsx")

CSV_GLOB = os.getenv("CSV_GLOB", _get("processing", "csv_glob", "*.csv"))
SOURCE_URL = os.getenv("SOURCE_URL", "").strip() or _get("processing", "source_url", None)

SCHEDULE_TIME = os.getenv("SCHEDULE_TIME", _get("processing", "schedule_time", "02:00"))
LOG_LEVEL = os.getenv("LOG_LEVEL", _get("logging", "level", "INFO")).upper()

DB_HOST = os.getenv("DB_HOST", _get("database", "host", "localhost"))
DB_PORT = int(os.getenv("DB_PORT", _get("database", "port", 5432)))
DB_NAME = os.getenv("DB_NAME", _get("database", "name", "sales"))
DB_USER = os.getenv("DB_USER", _get("database", "user", "postgres"))
DB_PASSWORD = os.getenv("DB_PASSWORD", _get("database", "password", "postgres"))
DB_BATCH_SIZE = int(os.getenv("DB_BATCH_SIZE", _get("database", "batch_size", 1000)))
DB_MAX_RETRIES = int(os.getenv("DB_MAX_RETRIES", _get("database", "max_retries", 3)))
DB_RETRY_BACKOFF_SECONDS = float(
    os.getenv("DB_RETRY_BACKOFF_SECONDS", _get("database", "retry_backoff_seconds", 2))
)

REPORT_PREFIX = os.getenv("REPORT_PREFIX", _get("reporting", "report_prefix", "sales_report"))

CSV_CHUNK_SIZE = int(os.getenv("CSV_CHUNK_SIZE", _get("processing", "csv_chunk_size", 0)))
CSV_USECOLS = os.getenv("CSV_USECOLS", "")
if CSV_USECOLS:
    CSV_USECOLS = [col.strip() for col in CSV_USECOLS.split(",") if col.strip()]
else:
    CSV_USECOLS = _get("processing", "usecols", [])

REQUIRED_COLUMNS = [
    "order_id",
    "product",
    "category",
    "quantity",
    "price",
    "customer_id",
    "city",
    "payment_method",
    "date",
]

PERF_WARN_SECONDS = float(
    os.getenv("PERF_WARN_SECONDS", _get("performance", "warn_seconds", 10))
)
