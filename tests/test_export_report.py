from pathlib import Path

import pandas as pd

from scripts.export_report import export_sales_report


def test_export_sales_report_creates_file(tmp_path: Path):
    product_df = pd.DataFrame(
        [{"product": "Laptop", "total_quantity": 2, "total_revenue": 2000.0}]
    )
    daily_df = pd.DataFrame(
        [{"date": "2026-04-28", "total_orders": 1, "total_revenue": 2000.0}]
    )
    summary = {"total_revenue": 2000.0}

    output_path = tmp_path / "report.xlsx"
    report_path = export_sales_report(
        {
            "revenue_per_product": product_df,
            "daily_revenue": daily_df,
            "summary_metrics": summary,
        },
        output_path=output_path,
    )

    assert report_path.exists()

    with pd.ExcelFile(report_path) as workbook:
        assert set(workbook.sheet_names) == {
            "Revenue per Product",
            "Daily Revenue",
            "Summary Metrics",
        }
