import polars as pl

def build_dataset() -> pl.DataFrame:
    # csv_path = Path(__file__).resolve().parent / "data" / "sample_data.csv"
    return pl.DataFrame({
        "x": [1, 2, 3, 4],
        "y": [2, 4, 6, 8],
    })