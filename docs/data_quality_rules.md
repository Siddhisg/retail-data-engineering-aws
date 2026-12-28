
# NorthStar Retail — Data Quality Rules

## 1. Project Source
- Source file: online_retail_II.xlsx
- Sheets: Year 2009-2010, Year 2010-2011
- Expected combined row count: 1,067,371
- Processing type: Batch
- Raw data must remain unchanged.

## 2. Initial Data Quality Rules

| Rule ID | Condition | Initial Action |
|---|---|---|
| DQ001 | Invoice is missing | Flag as invalid |
| DQ002 | StockCode is missing | Flag as invalid |
| DQ003 | Customer ID is missing | Retain and flag |
| DQ004 | Description is missing | Retain and flag |
| DQ005 | Quantity is negative | Retain and flag for return/cancellation review |
| DQ006 | Price is negative | Retain and flag for financial review |
| DQ007 | Price is zero | Retain and flag for investigation |
| DQ008 | Invoice starts with C | Flag as cancellation candidate |
| DQ009 | All business columns are identical | Flag as potential duplicate |
| DQ010 | InvoiceDate is missing or invalid | Flag as invalid |
| DQ011 | Quantity or Price is not numeric | Flag as invalid |

## 3. Processing Principles
- Never modify the raw source data.
- Do not delete records based only on an anomaly flag.
- Preserve cancellation, return and financial adjustment records.
- Record row counts before and after every transformation.
- Validate totals before publishing curated data.
- Final handling rules must be confirmed before production processing.
