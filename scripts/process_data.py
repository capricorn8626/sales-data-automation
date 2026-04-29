"""Utilities for processing sales data into aggregates."""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger("sales_pipeline")

REQUIRED_COLUMNS = ["order_id", "product", "quantity", "price", "date"]


def process_sales_data(df: pd.DataFrame) -> dict[str, pd.DataFrame | float]:
    """Process sales data and compute aggregate metrics.

    Adds a revenue column and calculates:
    - Revenue per product
    - Revenue per day
    - Total revenue

    Args:
        df: Cleaned sales DataFrame.

    Returns:
        Dictionary containing aggregate DataFrames and total revenue.
        Keys: revenue_per_product, revenue_per_day, total_revenue, enriched_df

    Raises:
        ValueError: If required columns are missing.
        Exception: For unexpected processing errors.
    """
    if df.empty:
        logger.warning("Input DataFrame is empty")
        return {
            "revenue_per_product": pd.DataFrame(),
            "revenue_per_day": pd.DataFrame(),
            "total_revenue": 0.0,
            "enriched_df": df,
        }

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        logger.error("Missing required columns: %s", ", ".join(missing))
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    try:
        enriched = df.copy()
        enriched["revenue"] = enriched["quantity"] * enriched["price"]

        revenue_per_product = (
            enriched.groupby("product", as_index=False, sort=False)
            .agg(total_quantity=("quantity", "sum"), total_revenue=("revenue", "sum"))
            .sort_values("total_revenue", ascending=False)
        )

        revenue_per_day = (
            enriched.groupby("date", as_index=False, sort=False)
            .agg(total_orders=("order_id", "count"), total_revenue=("revenue", "sum"))
            .sort_values("date")
        )

        total_revenue = float(enriched["revenue"].sum())

        logger.info("Processed %s rows (total_revenue=%.2f)", len(enriched), total_revenue)

        return {
            "revenue_per_product": revenue_per_product,
            "revenue_per_day": revenue_per_day,
            "total_revenue": total_revenue,
            "enriched_df": enriched,
        }
    except Exception:
        logger.exception("Failed to process sales data")
        raise
