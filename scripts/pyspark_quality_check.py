
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "outputs" / "retail_staging.csv"

spark = (
    SparkSession.builder
    .master("local[2]")
    .appName("NorthStarRetailQualityCheck")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    print("\nReading NorthStar Retail staging data...")

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(INPUT_FILE))
    )

    # Basic dataset checks
    total_rows = df.count()
    total_columns = len(df.columns)

    print("\n--- DATASET SUMMARY ---")
    print(f"Input file: {INPUT_FILE}")
    print(f"Total rows: {total_rows:,}")
    print(f"Total columns: {total_columns}")
    print(f"Columns: {df.columns}")

    # Required-column validation
    required_columns = [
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

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Required columns are missing: {missing_columns}"
        )

    print("\nSchema check: PASS")

    # Profile data-quality issues
    metrics = df.agg(
        F.sum(
            F.when(F.col("Invoice").isNull(), 1).otherwise(0)
        ).alias("missing_invoice"),

        F.sum(
            F.when(F.col("StockCode").isNull(), 1).otherwise(0)
        ).alias("missing_stock_code"),

        F.sum(
            F.when(F.col("Description").isNull(), 1).otherwise(0)
        ).alias("missing_description"),

        F.sum(
            F.when(F.col("Customer ID").isNull(), 1).otherwise(0)
        ).alias("missing_customer_id"),

        F.sum(
            F.when(F.col("InvoiceDate").isNull(), 1).otherwise(0)
        ).alias("missing_invoice_date"),

        F.sum(
            F.when(F.col("Quantity") < 0, 1).otherwise(0)
        ).alias("negative_quantity_rows"),

        F.sum(
            F.when(F.col("Price") < 0, 1).otherwise(0)
        ).alias("negative_price_rows"),

        F.sum(
            F.when(F.col("Price") == 0, 1).otherwise(0)
        ).alias("zero_price_rows"),
    ).first()

    print("\n--- DATA QUALITY METRICS ---")

    for name in metrics.asDict():
        print(f"{name}: {metrics[name]:,}")

    expected_rows = 1_067_371

    print("\n--- RECONCILIATION ---")
    print(f"Expected rows: {expected_rows:,}")
    print(f"Actual rows:   {total_rows:,}")
    print(f"Row count check: {'PASS' if total_rows == expected_rows else 'FAIL'}")

    print("\nPySpark quality check completed.")

finally:
    spark.stop()
