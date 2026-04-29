import pandas as pd
import pytest

from scripts.insert_data import insert_cleaned_data


def test_insert_cleaned_data_missing_columns_raises():
    df = pd.DataFrame([{"order_id": 1, "product": "Laptop"}])
    with pytest.raises(ValueError):
        insert_cleaned_data(None, df)
