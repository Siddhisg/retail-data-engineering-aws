# End-to-End Retail Data Engineering Pipeline

## Project Overview

This project demonstrates a retail data engineering pipeline using Python and PySpark to process historical and incremental retail datasets.

The pipeline focuses on data ingestion, data profiling, data quality validation, transformation, incremental batch processing and curated data generation.

## Technology Stack

- Python
- PySpark
- SQL
- Apache Parquet
- Amazon S3 (planned cloud storage architecture)
- AWS Glue, Athena and Redshift (target architecture)

## Project Architecture

<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/0029d4b2-7a42-498f-bd04-daacee8b4f7e" />


The pipeline follows a layered data processing approach:

1. **Source:** Historical Online Retail II dataset and incremental Excel batches.
2. **Bronze:** Raw source data ingestion.
3. **Silver:** Data cleaning, validation and transformation.
4. **Gold:** Curated datasets prepared for analytics.

## Repository Structure

- `data/` – Source and sample datasets
- `scripts/` – Python and PySpark pipeline scripts
- `docs/` – Data quality rules and source-to-target mapping
- `outputs/` – Curated data and validation results
- `logs/` – Pipeline execution logs
- `architecture/` – Architecture documentation

## Key Implementations

- Historical retail data processing
- Incremental batch processing
- Data profiling and quality checks
- Duplicate and missing-value analysis
- Negative quantity and price validation
- PySpark-based transformations
- Parquet output generation
- Curated data validation

## Data Quality

The pipeline evaluates duplicate records, missing values, invalid quantities, negative prices and zero-price records.

## Execution

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Run the pipeline:

```bash
python scripts/run_pipeline.py
```

Individual validation and transformation scripts are also available in the `scripts/` directory.

## Project Status

Hands-on data engineering portfolio project. Local Python and PySpark processing is implemented; AWS service deployment is a separate target architecture and is not represented as a completed production deployment.

## Author

Data Engineering Portfolio Project
