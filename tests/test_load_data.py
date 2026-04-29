from pathlib import Path

from scripts.load_data import load_csv


def test_load_csv_reads_file(tmp_path: Path):
    csv_path = tmp_path / "sales.csv"
    csv_path.write_text("order_id,product,quantity,price,date\n1,Laptop,2,1000,2026-04-28\n")

    df = load_csv(csv_path)

    assert len(df) == 1
    assert df.loc[0, "product"] == "Laptop"
