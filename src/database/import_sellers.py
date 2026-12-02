from pathlib import Path
import pandas as pd

from src.database.connection import engine

file_path = Path("data/raw/olist/olist_sellers_dataset.csv")

print("Reading sellers CSV...")

df = pd.read_csv(file_path)

print("Rows loaded:", len(df))

df.to_sql(
    name="sellers",
    con=engine,
    schema="raw",
    if_exists="fail",
    index=False,
    chunksize=5000
)

print("Sellers table imported successfully!")
