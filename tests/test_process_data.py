import pandas as pd

from scripts.process_data import process_sales_data


def test_process_sales_data_outputs():
    df = pd.DataFrame(
        [
            {
                "order_id": 1,
                "product": "Laptop",
                "category": "Electronics",
                "quantity": 2,
                "price": 1000.0,
                "customer_id": 100,
                "city": "Hanoi",
                "payment_method": "Cash",
                "date": "2026-04-28",
            },
            {
                "order_id": 2,
                "product": "Mouse",
                "category": "Accessories",
                "quantity": 1,
                "price": 20.0,
                "customer_id": 101,
                "city": "Hanoi",
                "payment_method": "Cash",
                "date": "2026-04-28",
            },
        ]
    )

    result = process_sales_data(df)

    assert result["total_revenue"] == 2020.0
    assert len(result["revenue_per_product"]) == 2
    assert len(result["revenue_per_day"]) == 1
    assert "revenue" in result["enriched_df"].columns
