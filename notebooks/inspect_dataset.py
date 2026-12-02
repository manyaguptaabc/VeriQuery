from pathlib import Path
import pandas as pd

data_folder = Path("data/raw/olist")

for file in data_folder.glob("*.csv"):
    df = pd.read_csv(file)

    print("\nFile:", file.name)
    print("Rows and columns:", df.shape)
    print("Column names:", list(df.columns))