
from pathlib import Path
from datetime import datetime
import logging
import time

import pyarrow as pa
import pyarrow.parquet as pq

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "outputs" / "retail_staging.csv"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "curated" / "retail"
OUTPUT_FILE = OUTPUT_DIR / "part-00000.parquet"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_FILE = LOG_DIR / "pipeline.log"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
    force=True,
)

logger = logging.getLogger("NorthStarRetail")

run_id = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
start_time = time.time()
source_count = 0
curated_count = 0

logger.info("Pipeline run started | run_id=%s", run_id)
logger.info("Input file: %s", INPUT_FILE)
logger.info("Output file: %s", OUTPUT_FILE)

spark = (
    SparkSession.builder
    .appName("NorthStarRetailCurate")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Staging input file not found: {INPUT_FILE}"
        )

    logger.info("Reading staging data")

    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(INPUT_FILE))
    )

    source_count = df.count()
    logger.info("Source row count: %s", f"{source_count:,}")

    # Standardize column names and text fields.
    df = (
        df.withColumnRenamed("Customer ID", "CustomerID")
        .withColumn("Invoice", F.trim(F.col("Invoice").cast("string")))
        .withColumn("StockCode", F.trim(F.col("StockCode").cast("string")))
        .withColumn("Country", F.trim(F.col("Country").cast("string")))
    )

    # Flag anomalies without deleting source records.
    df = (
        df
        .withColumn(
            "IsCancellationCandidate",
            F.coalesce(F.col("Invoice").startswith("C"), F.lit(False))
        )
        .withColumn(
            "HasMissingDescription",
            F.col("Description").isNull()
        )
        .withColumn(
            "HasMissingCustomerID",
            F.col("CustomerID").isNull()
        )
        .withColumn(
            "HasNegativeQuantity",
            F.col("Quantity") < 0
        )
        .withColumn(
            "HasNegativePrice",
            F.col("Price") < 0
        )
        .withColumn(
            "HasZeroPrice",
            F.col("Price") == 0
        )
        .withColumn(
            "LineValue",
            F.col("Quantity") * F.col("Price")
        )
    )

    logger.info("Data transformations completed")
    logger.info("Converting curated data to Parquet")

    # Windows workaround: this collects all rows in memory.
    # Sufficient RAM is required for the complete dataset.
    pandas_df = df.toPandas()
    arrow_table = pa.Table.from_pandas(
        pandas_df,
        preserve_index=False
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pq.write_table(
        arrow_table,
        OUTPUT_FILE,
        compression="snappy"
    )

    logger.info("Parquet file written successfully")

    # Verify that the output can be read and has the correct row count.
    verified_table = pq.read_table(OUTPUT_FILE)
    curated_count = verified_table.num_rows

    logger.info("Curated row count: %s", f"{curated_count:,}")
    logger.info("Output size: %s bytes", OUTPUT_FILE.stat().st_size)

    if curated_count != source_count:
        raise ValueError(
            f"Row count mismatch: source={source_count}, "
            f"curated={curated_count}"
        )

    elapsed_seconds = round(time.time() - start_time, 2)

    logger.info(
        "VALIDATION PASSED | source_rows=%s | curated_rows=%s",
        source_count,
        curated_count,
    )
    logger.info(
        "PIPELINE STATUS=SUCCESS | run_id=%s | duration_seconds=%s",
        run_id,
        elapsed_seconds,
    )

except Exception:
    elapsed_seconds = round(time.time() - start_time, 2)

    logger.exception(
        "PIPELINE STATUS=FAILED | run_id=%s | "
        "source_rows=%s | duration_seconds=%s",
        run_id,
        source_count,
        elapsed_seconds,
    )
    raise

finally:
    spark.stop()
    logger.info("Spark session stopped")
