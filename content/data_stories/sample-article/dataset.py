import polars as pl
from pathlib import Path

def build_dataset() -> pl.DataFrame:
    csv_path = Path(__file__).resolve().parent / "data" / "sample_data.csv"
    df = (pl.read_csv(csv_path))
    return df