from pathlib import Path
import pandas as pd

from src.database.connection import engine

file_path = Path("data/processed/customer_segments.csv")

print("Reading customer segments CSV...")

df = pd.read_csv(file_path)

print("Rows loaded:", len(df))
print("Columns:", list(df.columns))

df.to_sql(
    name="customer_segments",
    con=engine,
    schema="raw",
    if_exists="fail",
    index=False,
    chunksize=5000
)

print("Customer segments imported successfully!")
