from pathlib import Path
import pandas as pd

from src.database.connection import engine

file_path = Path("data/raw/olist/product_category_name_translation.csv")

print("Reading category translation CSV...")

df = pd.read_csv(file_path)

print("Rows loaded:", len(df))

df.to_sql(
    name="category_translation",
    con=engine,
    schema="raw",
    if_exists="fail",
    index=False,
    chunksize=1000
)

print("Category translation table imported successfully!")
