
from pathlib import Path
import pandas as pd

# Project root is the parent of the scripts folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent
FILE_PATH = PROJECT_ROOT / "data" / "online_retail_II.xlsx"

if not FILE_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {FILE_PATH}\n"
        "Place online_retail_II.xlsx inside the data folder."
    )

excel = pd.ExcelFile(FILE_PATH)
print("Workbook sheets:", excel.sheet_names)

for sheet in excel.sheet_names:
    print(f"\n{'=' * 60}")
    print(f"SHEET: {sheet}")

    df = pd.read_excel(FILE_PATH, sheet_name=sheet)

    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDuplicate rows:", df.duplicated().sum())

    print("\nFirst five records:")
    print(df.head().to_string(index=False))

    if "InvoiceDate" in df.columns:
        dates = pd.to_datetime(df["InvoiceDate"], errors="coerce")
        print("\nEarliest invoice date:", dates.min())
        print("Latest invoice date:", dates.max())
        print("Invalid invoice dates:", dates.isna().sum())

print("\nDataset inspection completed.")

