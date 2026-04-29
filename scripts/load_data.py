"""Utilities for loading CSV data."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from scripts import config

logger = logging.getLogger("sales_pipeline")


def load_csv(file_path: str | Path, usecols: list[str] | None = None) -> pd.DataFrame:
    """Load a CSV file into a pandas DataFrame.

    Args:
        file_path: Path to the CSV file.

    Returns:
        A pandas DataFrame with the CSV data.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty or cannot be parsed.
        Exception: For unexpected errors during loading.
    """
    path = Path(file_path)
    if not path.exists():
        logger.error("CSV file not found: %s", path)
        raise FileNotFoundError(f"CSV file not found: {path}")

    try:
        usecols = usecols or (config.CSV_USECOLS or None)
        try:
            if config.CSV_CHUNK_SIZE and config.CSV_CHUNK_SIZE > 0:
                chunks = pd.read_csv(
                    path,
                    chunksize=config.CSV_CHUNK_SIZE,
                    usecols=usecols,
                    low_memory=False,
                )
                df = pd.concat(chunks, ignore_index=True)
            else:
                df = pd.read_csv(path, usecols=usecols, low_memory=False)
        except ValueError as exc:
            logger.warning("Falling back to full CSV read: %s", exc)
            df = pd.read_csv(path, low_memory=False)
        if df.empty:
            logger.warning("CSV file is empty: %s", path)
        logger.info("Loaded CSV file: %s (rows=%s)", path, len(df))
        return df
    except pd.errors.EmptyDataError as exc:
        logger.exception("CSV file is empty or invalid: %s", path)
        raise ValueError(f"CSV file is empty or invalid: {path}") from exc
    except Exception as exc:  # pragma: no cover - unexpected errors
        logger.exception("Failed to load CSV file: %s", path)
        raise


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s - %(message)s")
    sample_path = Path("data") / "sales_dataset_10000.csv"
    dataframe = load_csv(sample_path)
    print(dataframe.head())
