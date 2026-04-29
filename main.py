from __future__ import annotations

import argparse
import logging
import os
import time
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env before importing config
load_dotenv()

from scripts import config
from scripts.clean_data import clean_sales_data
from scripts.export_report import export_sales_report
from scripts.insert_data import load_sales_to_db
from scripts.load_data import load_csv
from scripts.logger_config import setup_logging
from scripts.process_data import process_sales_data
from scripts.send_email import send_report_email


def _default_csv_path() -> Path:
    return Path(os.getenv("SALES_CSV", config.DATA_DIR / "sales_dataset_10000.csv"))


def run_pipeline(
    file_path: Path | None = None,
    export_path: Path | None = None,
    skip_db: bool = False,
    skip_email: bool = False,
) -> None:
    logger = logging.getLogger("sales_pipeline")
    file_path = file_path or _default_csv_path()

    logger.info("Pipeline started")
    try:
        pipeline_start = time.perf_counter()

        step_start = time.perf_counter()
        raw_df = load_csv(file_path)
        logger.info("Step load_csv completed in %.2fs", time.perf_counter() - step_start)

        step_start = time.perf_counter()
        clean_df = clean_sales_data(raw_df)
        logger.info("Step clean_sales_data completed in %.2fs", time.perf_counter() - step_start)
        if clean_df.empty:
            logger.warning("No valid rows after cleaning")
            return

        step_start = time.perf_counter()
        process_result = process_sales_data(clean_df)
        logger.info("Step process_sales_data completed in %.2fs", time.perf_counter() - step_start)

        if not skip_db:
            step_start = time.perf_counter()
            load_sales_to_db(clean_df)
            logger.info("Database load complete")
            logger.info("Step load_sales_to_db completed in %.2fs", time.perf_counter() - step_start)

        summary_metrics = {
            "total_revenue": process_result["total_revenue"],
            "total_orders": int(clean_df["order_id"].nunique()),
            "unique_products": int(clean_df["product"].nunique()),
            "start_date": clean_df["date"].min(),
            "end_date": clean_df["date"].max(),
        }

        step_start = time.perf_counter()
        report_path = export_sales_report(
            {
                "revenue_per_product": process_result["revenue_per_product"],
                "daily_revenue": process_result["revenue_per_day"],
                "summary_metrics": summary_metrics,
            },
            output_path=export_path,
        )
        logger.info("Report exported to %s", report_path)
        logger.info("Step export_sales_report completed in %.2fs", time.perf_counter() - step_start)

        if not skip_email:
            try:
                step_start = time.perf_counter()
                send_report_email(report_path=report_path)
                logger.info(
                    "Step send_report_email completed in %.2fs",
                    time.perf_counter() - step_start,
                )
            except Exception:
                logger.exception("Report email failed")
    except (FileNotFoundError, ValueError) as exc:
        logger.error("Pipeline input error: %s", exc)
    except Exception:
        logger.exception("Pipeline run failed")
    finally:
        if "pipeline_start" in locals():
            total_seconds = time.perf_counter() - pipeline_start
            logger.info("Pipeline finished in %.2fs", total_seconds)
            if total_seconds > config.PERF_WARN_SECONDS:
                logger.warning(
                    "Pipeline exceeded target (%.2fs > %.2fs)",
                    total_seconds,
                    config.PERF_WARN_SECONDS,
                )
        else:
            logger.info("Pipeline finished")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automated Sales Data Processing & Reporting"
    )
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run", help="Run the full pipeline")
    run_parser.add_argument(
        "--file",
        default=str(_default_csv_path()),
        help="Path to the sales CSV file",
    )
    run_parser.add_argument(
        "--export-path",
        default=None,
        help="Path to the Excel report output file",
    )
    run_parser.add_argument(
        "--skip-db",
        action="store_true",
        help="Skip database insert step",
    )
    run_parser.add_argument(
        "--skip-email",
        action="store_true",
        help="Skip sending the report email",
    )

    email_parser = subparsers.add_parser("send-email", help="Send report email only")
    email_parser.add_argument(
        "--report-path",
        default=str(config.REPORT_PATH),
        help="Path to the report to attach",
    )

    gui_parser = subparsers.add_parser("gui", help="Launch the GUI")
    gui_parser.add_argument(
        "--file",
        default=str(_default_csv_path()),
        help="Default CSV path for the GUI",
    )

    return parser.parse_args()


def main() -> None:
    setup_logging(config.LOGS_DIR, config.LOG_LEVEL)
    args = parse_args()
    command = args.command or "run"

    if command == "run":
        export_path = Path(args.export_path) if args.export_path else None
        run_pipeline(
            Path(args.file),
            export_path=export_path,
            skip_db=args.skip_db,
            skip_email=args.skip_email,
        )
        return

    if command == "send-email":
        send_report_email(report_path=Path(args.report_path))
        return

    if command == "gui":
        from scripts.gui_app import launch_gui

        launch_gui(Path(args.file))
        return

    run_pipeline(Path(_default_csv_path()))


if __name__ == "__main__":
    main()
