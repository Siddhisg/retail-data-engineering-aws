
from pathlib import Path

import pyarrow.parquet as pq

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARQUET_FILE = (
    PROJECT_ROOT
    / "outputs"
    / "curated"
    / "retail"
    / "part-00000.parquet"
)

EXPECTED_ROWS = 1_067_371

EXPECTED_FLAG_COUNTS = {
    "IsCancellationCandidate": 19_494,
    "HasMissingDescription": 4_382,
    "HasMissingCustomerID": 243_007,
    "HasNegativeQuantity": 22_950,
    "HasNegativePrice": 5,
    "HasZeroPrice": 6_202,
}

REQUIRED_COLUMNS = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "CustomerID",
    "Country",
    "SourceSheet",
    *EXPECTED_FLAG_COUNTS.keys(),
    "LineValue",
]

errors = []


def check(condition, success_message, failure_message):
    if condition:
        print(f"PASS: {success_message}")
    else:
        print(f"FAIL: {failure_message}")
        errors.append(failure_message)


print("Starting curated data validation...")
print(f"File: {PARQUET_FILE}")

if not PARQUET_FILE.exists():
    raise FileNotFoundError(
        f"Curated Parquet file not found: {PARQUET_FILE}"
    )

table = pq.read_table(PARQUET_FILE)
df = table.to_pandas()

print(f"\nTotal rows: {len(df):,}")
print(f"Total columns: {len(df.columns)}")

# 1. Validate row count
check(
    len(df) == EXPECTED_ROWS,
    f"Row count matches expected {EXPECTED_ROWS:,}.",
    f"Expected {EXPECTED_ROWS:,} rows but found {len(df):,}.",
)

# 2. Validate schema
missing_columns = [
    column for column in REQUIRED_COLUMNS
    if column not in df.columns
]

check(
    not missing_columns,
    "All required columns are present.",
    f"Missing required columns: {missing_columns}",
)

# 3. Validate required fields
# Description and CustomerID are deliberately excluded because
# missing values are known anomalies in this source dataset.
for column in ["Invoice", "StockCode", "InvoiceDate"]:
    if column in df.columns:
        null_count = int(df[column].isna().sum())
        check(
            null_count == 0,
            f"{column} has no null values.",
            f"{column} contains {null_count:,} null values.",
        )

# 4. Validate data-quality flag counts
print("\nData-quality flag counts:")

for column, expected_count in EXPECTED_FLAG_COUNTS.items():
    if column not in df.columns:
        check(
            False,
            "",
            f"Cannot validate missing flag column: {column}",
        )
        continue

    actual_count = int(df[column].fillna(False).sum())
    print(f"  {column}: {actual_count:,}")

    check(
        actual_count == expected_count,
        f"{column} count matches expected {expected_count:,}.",
        (
            f"{column}: expected {expected_count:,}, "
            f"found {actual_count:,}."
        ),
    )

# 5. Validate the derived LineValue calculation
if {"Quantity", "Price", "LineValue"}.issubset(df.columns):
    expected_line_value = df["Quantity"] * df["Price"]

    mismatch_count = int(
        (
            (df["LineValue"] - expected_line_value).abs() > 1e-9
        ).fillna(False).sum()
    )

    check(
        mismatch_count == 0,
        "LineValue matches Quantity multiplied by Price.",
        f"Found {mismatch_count:,} LineValue calculation mismatches.",
    )

# Final result
print("\n" + "=" * 55)

if errors:
    print(f"VALIDATION FAILED: {len(errors)} check(s) failed.")
    for error in errors:
        print(f"- {error}")
    raise SystemExit(1)

print("VALIDATION PASSED: All checks succeeded.")
