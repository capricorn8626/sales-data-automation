from __future__ import annotations

import logging
import time
from typing import Callable

import schedule

DEFAULT_RUN_TIME = "08:00"


def run_scheduled(job_func: Callable[[], None], run_time: str) -> None:
    logger = logging.getLogger("sales_pipeline")
    schedule.clear()
    schedule.every().day.at(run_time).do(job_func)

    logger.info("Scheduler started, running daily at %s", run_time)
    while True:
        schedule.run_pending()
        time.sleep(1)


def run_daily_pipeline() -> None:
    """Run the main pipeline every day at the default time."""
    from main import run_pipeline

    run_scheduled(run_pipeline, DEFAULT_RUN_TIME)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s - %(message)s")
    run_daily_pipeline()
