"""Utilities for cleaning sales data."""

from __future__ import annotations

import logging

import pandas as pd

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


def clean_sales_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean sales data by removing duplicates and invalid records.

    Steps performed:
    - Remove duplicate rows
    - Handle missing values
    - Normalize date format to YYYY-MM-DD
    - Ensure quantity and price are numeric
    - Remove invalid records

    Args:
        df: Input DataFrame containing raw sales records.

    Returns:
        A cleaned DataFrame.

    Raises:
        ValueError: If required columns are missing.
        Exception: For unexpected errors during cleaning.
    """
    if df.empty:
        logger.warning("Input DataFrame is empty")
        return df

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        logger.error("Missing required columns: %s", ", ".join(missing))
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    try:
        cleaned = df.copy()

        cleaned["quantity"] = pd.to_numeric(
            cleaned["quantity"], errors="coerce", downcast="integer"
        )
        cleaned["price"] = pd.to_numeric(
            cleaned["price"], errors="coerce", downcast="float"
        )
        cleaned["date"] = pd.to_datetime(
            cleaned["date"], format="%Y-%m-%d", errors="coerce"
        )

        cleaned = cleaned.dropna(
            subset=[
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
        )

        cleaned = cleaned[(cleaned["quantity"] > 0) & (cleaned["price"] >= 0)]
        cleaned = cleaned.drop_duplicates(subset=["order_id"], keep="last")

        cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")

        logger.info("Cleaned data rows: %s", len(cleaned))
        return cleaned.reset_index(drop=True)
    except Exception:
        logger.exception("Failed to clean sales data")
        raise
