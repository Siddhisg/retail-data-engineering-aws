
# NorthStar Retail — Source-to-Target Mapping

| Source Column | Target Column | Target Type | Rule |
|---|---|---|---|
| Invoice | invoice_id | STRING | Preserve invoice identifiers, including C prefix |
| StockCode | stock_code | STRING | Preserve letters and leading zeros if present |
| Description | description | STRING | Retain nulls and flag them |
| Quantity | quantity | INTEGER | Preserve negative quantities |
| InvoiceDate | invoice_date | TIMESTAMP | Parse and validate |
| Price | unit_price | DECIMAL(12,4) | Preserve zero and negative values |
| Customer ID | customer_id | STRING | Preserve missing values as NULL |
| Country | country | STRING | Retain source value |
| SourceSheet | source_sheet | STRING | Add during ingestion to identify source sheet |

## Derived Columns
- line_amount = quantity * unit_price
- is_cancellation_candidate = invoice_id starts with C
- has_missing_customer_id = customer_id is NULL
- has_missing_description = description is NULL
- is_potential_duplicate = determined by duplicate-check logic

## Important
- Preserve the original source values.
- Do not treat line_amount as final recognised revenue without defining return and adjustment handling.
- Verify data types and totals during transformation.
