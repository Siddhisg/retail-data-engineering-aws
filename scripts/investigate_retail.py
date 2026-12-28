
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "online_retail_II.xlsx"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

sheets = pd.read_excel(FILE, sheet_name=None)
df = pd.concat(
    [frame.assign(SourceSheet=name)
     for name, frame in sheets.items()],
    ignore_index=True
)

# Keep invoice values as strings for safe prefix checking.
invoice = df["Invoice"].astype("string").str.strip()
cancel_candidate = invoice.str.upper().str.startswith("C", na=False)

print("\n1. Cancellation-candidate examples")
print(df.loc[cancel_candidate].head(20).to_string(index=False))

print("\n2. Negative quantity examples")
print(df.loc[df["Quantity"] < 0].head(20).to_string(index=False))

print("\n3. Negative price examples")
print(df.loc[df["Price"] < 0].to_string(index=False))

print("\n4. Zero-price examples")
print(df.loc[df["Price"] == 0].head(20).to_string(index=False))

print("\n5. Missing customer ID examples")
print(df.loc[df["Customer ID"].isna()].head(10).to_string(index=False))

# Inspect exact duplicate groups across the combined dataset.
data_columns = [
    c for c in df.columns if c != "SourceSheet"
]
duplicate_mask = df.duplicated(
    subset=data_columns, keep=False
)

print("\n6. Example exact-duplicate groups")
print(
    df.loc[duplicate_mask]
      .sort_values(data_columns, na_position="last")
      .head(30)
      .to_string(index=False)
)

# Save samples for review.
df.loc[cancel_candidate].head(500).to_csv(
    OUT / "cancellation_candidates.csv", index=False
)
df.loc[df["Quantity"] < 0].head(500).to_csv(
    OUT / "negative_quantity_samples.csv", index=False
)
df.loc[df["Price"] < 0].to_csv(
    OUT / "negative_price_records.csv", index=False
)
df.loc[df["Price"] == 0].head(500).to_csv(
    OUT / "zero_price_samples.csv", index=False
)
df.loc[duplicate_mask].head(500).to_csv(
    OUT / "duplicate_samples.csv", index=False
)

print(f"\nInvestigation samples saved in: {OUT}")
