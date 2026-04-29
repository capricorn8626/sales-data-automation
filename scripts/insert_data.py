"""Insert cleaned sales data into PostgreSQL."""

from __future__ import annotations

import logging
import time

import pandas as pd
import psycopg2
from psycopg2 import sql
from psycopg2.extras import execute_values

from scripts import config

logger = logging.getLogger("sales_pipeline")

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

SALES_TABLE_SCHEMA = """
CREATE TABLE IF NOT EXISTS sales (
    order_id INTEGER PRIMARY KEY,
    product TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    price NUMERIC(12, 2) NOT NULL,
    customer_id INTEGER NOT NULL,
    city TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    date DATE NOT NULL,
    loaded_at TIMESTAMP NOT NULL DEFAULT NOW()
);
"""


def get_connection():
    """Create a PostgreSQL connection using config settings."""
    return psycopg2.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        dbname=config.DB_NAME,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
    )


def create_sales_table(conn) -> None:
    """Create the sales table if it does not exist."""
    with conn.cursor() as cur:
        cur.execute(SALES_TABLE_SCHEMA)


def _chunk_rows(rows: list[tuple], batch_size: int) -> list[list[tuple]]:
    return [rows[i : i + batch_size] for i in range(0, len(rows), batch_size)]


def _execute_with_retry(func, *args, **kwargs):
    last_error = None
    max_retries = max(1, config.DB_MAX_RETRIES)
    for attempt in range(1, max_retries + 1):
        try:
            return func(*args, **kwargs)
        except psycopg2.OperationalError as exc:
            last_error = exc
            wait_seconds = config.DB_RETRY_BACKOFF_SECONDS * attempt
            logger.warning(
                "Database operation failed (attempt %s/%s). Retrying in %.1fs.",
                attempt,
                max_retries,
                wait_seconds,
            )
            time.sleep(wait_seconds)
    raise last_error


def insert_cleaned_data(conn, df: pd.DataFrame, table_name: str = "sales") -> int:
    """Insert cleaned sales records into the database.

    Args:
        conn: Active PostgreSQL connection.
        df: Cleaned DataFrame with required columns.
        table_name: Target table name.

    Returns:
        Number of inserted rows.

    Raises:
        ValueError: If required columns are missing.
    """
    if df.empty:
        logger.warning("No data to insert")
        return 0

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    data = df[REQUIRED_COLUMNS].copy()
    values = [tuple(row) for row in data.itertuples(index=False, name=None)]

    query = sql.SQL(
        "INSERT INTO {table} (order_id, product, category, quantity, price, customer_id, "
        "city, payment_method, date) VALUES %s "
        "ON CONFLICT (order_id) DO UPDATE SET "
        "product = EXCLUDED.product, "
        "category = EXCLUDED.category, "
        "quantity = EXCLUDED.quantity, "
        "price = EXCLUDED.price, "
        "customer_id = EXCLUDED.customer_id, "
        "city = EXCLUDED.city, "
        "payment_method = EXCLUDED.payment_method, "
        "date = EXCLUDED.date"
    ).format(table=sql.Identifier(table_name))

    batch_size = max(1, min(config.DB_BATCH_SIZE, len(values)))
    batches = _chunk_rows(values, batch_size)

    with conn.cursor() as cur:
        for batch in batches:
            execute_values(cur, query, batch, page_size=batch_size)

    return len(values)


def load_sales_to_db(df: pd.DataFrame, table_name: str = "sales") -> int:
    """Create the table if needed and insert sales data.

    Args:
        df: Cleaned DataFrame ready for insertion.
        table_name: Target table name.

    Returns:
        Number of inserted rows.
    """
    try:
        def _work():
            with get_connection() as conn:
                create_sales_table(conn)
                inserted = insert_cleaned_data(conn, df, table_name=table_name)
                conn.commit()
                logger.info("Inserted %s rows into %s", inserted, table_name)
                return inserted

        return _execute_with_retry(_work)
    except Exception:
        logger.exception("Failed to insert sales data")
        raise
