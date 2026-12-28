
from pathlib import Path
import pandas as pd

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_FILE = PROJECT_ROOT / "data" / "online_retail_II.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
STAGING_FILE = OUTPUT_DIR / "retail_staging.csv"

EXPECTED_SHEETS = [
    "Year 2009-2010",
    "Year 2010-2011",
]

EXPECTED_COLUMNS = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
]


def main():
    print("Starting NorthStar Retail batch preparation...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Source workbook not found: {SOURCE_FILE}"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frames = []

    # Read and validate each source sheet
    with pd.ExcelFile(SOURCE_FILE) as workbook:
        missing_sheets = set(EXPECTED_SHEETS) - set(workbook.sheet_names)

        if missing_sheets:
            raise ValueError(
                f"Missing expected sheets: {sorted(missing_sheets)}"
            )

        for sheet_name in EXPECTED_SHEETS:
            print(f"\nReading sheet: {sheet_name}")

            df = pd.read_excel(
                workbook,
                sheet_name=sheet_name,
                dtype={
                    "Invoice": "string",
                    "StockCode": "string",
                    "Customer ID": "string",
                },
            )

            # Validate source schema
            missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)

            if missing_columns:
                raise ValueError(
                    f"{sheet_name} is missing columns: "
                    f"{sorted(missing_columns)}"
                )

            # Keep expected source columns in a consistent order
            df = df[EXPECTED_COLUMNS].copy()

            # Record the source sheet for traceability
            df["SourceSheet"] = sheet_name

            print(f"Rows read: {len(df):,}")
            frames.append(df)

    # Combine both sheets without removing any rows
    combined = pd.concat(frames, ignore_index=True)

    # Validate row count before writing
    expected_total = sum(len(frame) for frame in frames)

    if len(combined) != expected_total:
        raise ValueError(
            f"Row-count mismatch: expected {expected_total}, "
            f"got {len(combined)}"
        )

    # Save a staging copy; the original workbook remains unchanged
    combined.to_csv(
        STAGING_FILE,
        index=False,
        na_rep="",
        encoding="utf-8",
    )

    # Read-back validation
    saved = pd.read_csv(
        STAGING_FILE,
        dtype={
            "Invoice": "string",
            "StockCode": "string",
            "Customer ID": "string",
            "SourceSheet": "string",
        },
    )

    if len(saved) != len(combined):
        raise ValueError(
            f"Saved row-count mismatch: expected {len(combined)}, "
            f"got {len(saved)}"
        )

    print("\nBatch preparation completed successfully.")
    print(f"Combined rows: {len(combined):,}")
    print(f"Columns: {len(combined.columns)}")
    print(f"Output file: {STAGING_FILE}")
    print(f"Read-back rows: {len(saved):,}")


if __name__ == "__main__":
    main()
