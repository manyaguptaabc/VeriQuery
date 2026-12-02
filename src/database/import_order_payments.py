from pathlib import Path
import pandas as pd

from src.database.connection import engine

file_path = Path("data/raw/olist/olist_order_payments_dataset.csv")

print("Reading order payments CSV...")

df = pd.read_csv(file_path)

print("Rows loaded:", len(df))

df.to_sql(
    name="order_payments",
    con=engine,
    schema="raw",
    if_exists="fail",
    index=False,
    chunksize=5000
)

print("Order payments table imported successfully!")
