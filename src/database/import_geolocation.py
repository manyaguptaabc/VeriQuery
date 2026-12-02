from pathlib import Path
import pandas as pd

from src.database.connection import engine

file_path = Path("data/raw/olist/olist_geolocation_dataset.csv")

print("Starting geolocation import in batches...")

total_rows = 0

for chunk in pd.read_csv(file_path, chunksize=10000):
    chunk.to_sql(
        name="geolocation",
        con=engine,
        schema="raw",
        if_exists="append" if total_rows > 0 else "fail",
        index=False,
        chunksize=2000
    )

    total_rows += len(chunk)

    print(f"Imported {total_rows:,} rows...")

print("\nGeolocation table imported successfully!")
print("Total records imported:", total_rows)
