import pandas as pd

from scripts.clean_data import clean_sales_data


def test_clean_sales_data_removes_invalid_rows():
    df = pd.DataFrame(
        [
            {
                "order_id": 1,
                "product": "Laptop",
                "category": "Electronics",
                "quantity": 2,
                "price": 1200.0,
                "customer_id": 101,
                "city": "Hanoi",
                "payment_method": "Cash",
                "date": "2026-04-29",
            },
            {
                "order_id": 1,
                "product": "Laptop",
                "category": "Electronics",
                "quantity": 2,
                "price": 1200.0,
                "customer_id": 101,
                "city": "Hanoi",
                "payment_method": "Cash",
                "date": "2026-04-29",
            },
            {
                "order_id": 2,
                "product": "Mouse",
                "category": "Accessories",
                "quantity": "bad",
                "price": 25.0,
                "customer_id": 102,
                "city": "Da Nang",
                "payment_method": "Card",
                "date": "2026-04-29",
            },
        ]
    )

    cleaned = clean_sales_data(df)

    assert len(cleaned) == 1
    assert cleaned.loc[0, "order_id"] == 1
    assert cleaned.loc[0, "date"] == "2026-04-29"
