
import sys

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp, lit
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from pyspark.context import SparkContext

args = getResolvedOptions(
    sys.argv,
    ["JOB_NAME", "SOURCE_PATH", "OUTPUT_PATH", "BATCH_ID"]
)

sc = SparkContext.getOrCreate()
glue_context = GlueContext(sc)
spark = glue_context.spark_session

job = Job(glue_context)
job.init(args["JOB_NAME"], args)

source_path = args["SOURCE_PATH"]
output_path = args["OUTPUT_PATH"]
batch_id = args["BATCH_ID"]

# Read the incremental CSV batch from S3
df = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(source_path)
)

input_count = df.count()

if input_count == 0:
    raise ValueError("Incremental batch is empty")

# Add data-quality flags and processing metadata
df = (
    df.withColumn(
        "IsCancellationCandidate",
        col("Invoice").startswith("C")
    )
    .withColumn(
        "HasMissingDescription",
        col("Description").isNull()
    )
    .withColumn(
        "HasMissingCustomerID",
        col("Customer ID").isNull()
    )
    .withColumn(
        "HasNegativeQuantity",
        col("Quantity") < 0
    )
    .withColumn(
        "HasNegativePrice",
        col("Price") < 0
    )
    .withColumn(
        "HasZeroPrice",
        col("Price") == 0
    )
    .withColumn(
        "LineValue",
        col("Quantity") * col("Price")
    )
    .withColumn("BatchID", lit(batch_id))
    .withColumn("ProcessedAt", current_timestamp())
)

# Write to a separate output path
df.write.mode("errorifexists").parquet(output_path)

# Verify that the output contains all input rows
output_count = spark.read.parquet(output_path).count()

if input_count != output_count:
    raise ValueError(
        f"Row-count mismatch: input={input_count}, output={output_count}"
    )

print(f"Batch ID: {batch_id}")
print(f"Input rows: {input_count}")
print(f"Output rows: {output_count}")
print("Incremental batch validation passed")

job.commit()
