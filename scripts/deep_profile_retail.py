
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
FILE_PATH = PROJECT_ROOT / "data" / "online_retail_II.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load both sheets and retain the source sheet name
sheets = pd.read_excel(FILE_PATH, sheet_name=None)

frames = []
for sheet_name, df in sheets.items():
    df["SourceSheet"] = sheet_name
    frames.append(df)

retail = pd.concat(frames, ignore_index=True)

# Calculate profiling metrics
checks = {
    "total_rows": len(retail),
    "exact_duplicate_rows": int(
        retail.duplicated(
            subset=retail.columns.drop("SourceSheet").tolist()
        ).sum()
    ),
    "missing_customer_ids": int(retail["Customer ID"].isna().sum()),
    "missing_descriptions": int(retail["Description"].isna().sum()),
    "negative_quantity_rows": int((retail["Quantity"] < 0).sum()),
    "zero_quantity_rows": int((retail["Quantity"] == 0).sum()),
    "negative_price_rows": int((retail["Price"] < 0).sum()),
    "zero_price_rows": int((retail["Price"] == 0).sum()),
    "missing_stock_codes": int(retail["StockCode"].isna().sum()),
    "missing_invoice_dates": int(retail["InvoiceDate"].isna().sum()),
}

print("COMBINED DATASET PROFILE")
print("=" * 45)
for name, value in checks.items():
    print(f"{name}: {value:,}")

# Inspect invoice patterns; do not assume every C-prefixed invoice
# or negative quantity is invalid without checking the source semantics.
invoice_text = retail["Invoice"].astype("string").str.strip()
print("\nInvoice values beginning with C:")
print(invoice_text.str.upper().str.startswith("C", na=False).sum())

print("\nTop 15 stock codes by row count:")
print(retail["StockCode"].value_counts().head(15))

print("\nQuantity summary:")
print(retail["Quantity"].describe())

print("\nPrice summary:")
print(retail["Price"].describe())

# Save a repeatable profile report
pd.DataFrame(
    [{"check": key, "value": value} for key, value in checks.items()]
).to_csv(OUTPUT_DIR / "data_quality_profile.csv", index=False)

# Save invoice status and quantity combinations for review
retail.groupby(
    ["Invoice", "Quantity"], dropna=False
).size().reset_index(name="row_count").to_csv(
    OUTPUT_DIR / "invoice_quantity_review.csv", index=False
)

print(f"\nReports saved to: {OUTPUT_DIR}")
