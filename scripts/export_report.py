"""Utilities for exporting sales reports to Excel."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Mapping

import pandas as pd
from openpyxl.styles import Font

from scripts import config

logger = logging.getLogger("sales_pipeline")


def _to_dataframe(value: Any, columns: list[str] | None = None) -> pd.DataFrame:
    if isinstance(value, pd.DataFrame):
        return value
    if isinstance(value, Mapping):
        return pd.DataFrame(list(value.items()), columns=columns or ["metric", "value"])
    if value is None:
        return pd.DataFrame()
    raise ValueError("Unsupported summary data format")


def _apply_formatting(worksheet) -> None:
    header_font = Font(bold=True)
    for cell in worksheet[1]:
        cell.font = header_font

    for column_cells in worksheet.columns:
        max_len = 0
        for cell in column_cells:
            value = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, len(value))
        column_letter = column_cells[0].column_letter
        worksheet.column_dimensions[column_letter].width = min(max_len + 2, 50)


def export_sales_report(
    summary_data: Mapping[str, Any],
    output_path: Path | None = None,
) -> Path:
    """Export aggregated sales data to an Excel report.

    Args:
        summary_data: Dictionary containing the aggregated DataFrames and summary metrics.
            Expected keys: revenue_per_product, daily_revenue, summary_metrics.

    Returns:
        Path to the generated Excel report.

    Raises:
        ValueError: If required summary keys are missing or invalid.
        Exception: For unexpected export errors.
    """
    if "revenue_per_product" in summary_data:
        revenue_per_product = summary_data["revenue_per_product"]
    else:
        revenue_per_product = summary_data.get("Revenue per Product")

    if "daily_revenue" in summary_data:
        daily_revenue = summary_data["daily_revenue"]
    else:
        daily_revenue = summary_data.get("revenue_per_day")

    if "summary_metrics" in summary_data:
        summary_metrics = summary_data["summary_metrics"]
    else:
        summary_metrics = summary_data.get("summary")

    if revenue_per_product is None or daily_revenue is None or summary_metrics is None:
        raise ValueError(
            "summary_data must include revenue_per_product, daily_revenue, and summary_metrics"
        )

    report_path = output_path or Path(config.REPORT_PATH)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
            product_df = _to_dataframe(revenue_per_product)
            daily_df = _to_dataframe(daily_revenue)
            summary_df = _to_dataframe(summary_metrics, columns=["metric", "value"])

            product_df.to_excel(writer, sheet_name="Revenue per Product", index=False)
            daily_df.to_excel(writer, sheet_name="Daily Revenue", index=False)
            summary_df.to_excel(writer, sheet_name="Summary Metrics", index=False)

            for worksheet in writer.sheets.values():
                _apply_formatting(worksheet)

        logger.info("Report exported to %s", report_path)
        return report_path
    except Exception:
        logger.exception("Failed to export sales report")
        raise
