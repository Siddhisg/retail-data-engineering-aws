
from pathlib import Path
import json
import pandas as pd
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_FILE = PROJECT_ROOT / "data" / "online_retail_II.xlsx"
STAGING_FILE = PROJECT_ROOT / "outputs" / "retail_staging.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
AUDIT_FILE = OUTPUT_DIR / "retail_ingestion_audit.json"

EXPECTED_COLUMNS = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country",
    "SourceSheet",
]

EXPECTED_SHEETS = [
    "Year 2009-2010",
    "Year 2010-2011",
]


def main():
    print("Starting staging validation...")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(f"Source not found: {SOURCE_FILE}")

    if not STAGING_FILE.exists():
        raise FileNotFoundError(f"Staging file not found: {STAGING_FILE}")

    # Get source counts directly from the workbook
    with pd.ExcelFile(SOURCE_FILE) as workbook:
        missing_sheets = set(EXPECTED_SHEETS) - set(workbook.sheet_names)

        if missing_sheets:
            raise ValueError(f"Missing sheets: {sorted(missing_sheets)}")

        source_counts = {}
        for sheet in EXPECTED_SHEETS:
            source_counts[sheet] = len(
                pd.read_excel(
                    workbook,
                    sheet_name=sheet,
                    usecols=["Invoice"],
                )
            )

    expected_rows = sum(source_counts.values())

    # Read the staging dataset
    df = pd.read_csv(
        STAGING_FILE,
        dtype={
            "Invoice": "string",
            "StockCode": "string",
            "Customer ID": "string",
            "SourceSheet": "string",
        },
        low_memory=False,
    )

    # Schema validation
    missing_columns = sorted(set(EXPECTED_COLUMNS) - set(df.columns))
    unexpected_columns = sorted(set(df.columns) - set(EXPECTED_COLUMNS))

    if missing_columns:
        raise ValueError(f"Missing staging columns: {missing_columns}")

    if unexpected_columns:
        raise ValueError(f"Unexpected staging columns: {unexpected_columns}")

    # Row-count validation
    staging_rows = len(df)
    row_count_pass = staging_rows == expected_rows

    # Verify each sheet's row count
    staging_counts = df["SourceSheet"].value_counts().to_dict()
    sheet_checks = {}

    for sheet in EXPECTED_SHEETS:
        actual = int(staging_counts.get(sheet, 0))
        expected = int(source_counts[sheet])

        sheet_checks[sheet] = {
            "source_rows": expected,
            "staging_rows": actual,
            "passed": actual == expected,
        }

    # Data-quality metrics (measure only; do not modify rows)
    metrics = {
        "missing_invoice": int(df["Invoice"].isna().sum()),
        "missing_stock_code": int(df["StockCode"].isna().sum()),
        "missing_description": int(df["Description"].isna().sum()),
        "missing_customer_id": int(df["Customer ID"].isna().sum()),
        "missing_invoice_date": int(df["InvoiceDate"].isna().sum()),
        "negative_quantity_rows": int(
            pd.to_numeric(df["Quantity"], errors="coerce").lt(0).sum()
        ),
        "negative_price_rows": int(
            pd.to_numeric(df["Price"], errors="coerce").lt(0).sum()
        ),
        "zero_price_rows": int(
            pd.to_numeric(df["Price"], errors="coerce").eq(0).sum()
        ),
        "exact_duplicate_rows": int(
            df.duplicated(subset=EXPECTED_COLUMNS[:-1], keep="first").sum()
        ),
    }

    # Numeric summaries for reconciliation
    quantity = pd.to_numeric(df["Quantity"], errors="coerce")
    price = pd.to_numeric(df["Price"], errors="coerce")

    quantity_sum = float(quantity.sum())
    line_amount_sum = float((quantity * price).sum())

    # Check source sheet labels
    invalid_source_labels = int(
        (~df["SourceSheet"].isin(EXPECTED_SHEETS)).sum()
    )

    all_sheet_checks_pass = all(
        result["passed"] for result in sheet_checks.values()
    )

    overall_pass = (
        row_count_pass
        and all_sheet_checks_pass
        and invalid_source_labels == 0
        and not missing_columns
        and not unexpected_columns
    )

    audit = {
        "project": "NorthStar Retail",
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "source_file": SOURCE_FILE.name,
        "staging_file": str(STAGING_FILE),
        "status": "PASS" if overall_pass else "FAIL",
        "source_rows": expected_rows,
        "staging_rows": staging_rows,
        "row_count_difference": staging_rows - expected_rows,
        "row_count_check_passed": row_count_pass,
        "sheet_row_count_checks": sheet_checks,
        "invalid_source_labels": invalid_source_labels,
        "missing_columns": missing_columns,
        "unexpected_columns": unexpected_columns,
        "data_quality_metrics": metrics,
        "quantity_sum": quantity_sum,
        "quantity_times_price_sum": line_amount_sum,
        "note": (
            "Quality metrics are diagnostic only. "
            "No rows were cleaned or deleted. "
            "Quantity-times-price is not necessarily recognised revenue."
        ),
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    AUDIT_FILE.write_text(
        json.dumps(audit, indent=2),
        encoding="utf-8",
    )

    print("\n--- VALIDATION RESULTS ---")
    print(f"Source rows: {expected_rows:,}")
    print(f"Staging rows: {staging_rows:,}")
    print(f"Row-count difference: {staging_rows - expected_rows:,}")
    print(f"Schema check: {'PASS' if not missing_columns and not unexpected_columns else 'FAIL'}")
    print(f"Sheet row-count checks: {'PASS' if all_sheet_checks_pass else 'FAIL'}")
    print(f"Invalid source labels: {invalid_source_labels}")
    print(f"Overall status: {audit['status']}")
    print(f"Audit report: {AUDIT_FILE}")

    print("\n--- DATA QUALITY METRICS ---")
    for name, value in metrics.items():
        print(f"{name}: {value:,}")

    if not overall_pass:
        raise RuntimeError("Staging validation failed. Review the audit report.")


if __name__ == "__main__":
    main()