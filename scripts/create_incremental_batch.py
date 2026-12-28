
from pathlib import Path
import pandas as pd

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

SOURCE_FILE = PROJECT_ROOT / "outputs" / "retail_staging.csv"
OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "incremental" / "retail_batch_001.csv"
)

# Check that the original source exists
if not SOURCE_FILE.exists():
    raise FileNotFoundError(
        f"Source file not found: {SOURCE_FILE}\n"
        "Check where retail_staging.csv is stored."
    )

# Read source data
df = pd.read_csv(SOURCE_FILE)

if len(df) < 100:
    raise ValueError("The source file contains fewer than 100 rows.")

# Create a separate 100-row practice batch
batch = df.head(100).copy()

# Create the destination folder and save the CSV
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
batch.to_csv(OUTPUT_FILE, index=False)

# Verify the file
check = pd.read_csv(OUTPUT_FILE)

assert len(check) == 100, "Expected exactly 100 rows"
assert list(check.columns) == list(df.columns), "Schema mismatch"

print("Batch created successfully!")
print(f"Rows: {len(check)}")
print(f"Columns: {len(check.columns)}")
print(f"File: {OUTPUT_FILE}")
print("VALIDATION PASSED")
