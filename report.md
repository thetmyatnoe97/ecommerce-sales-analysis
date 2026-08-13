# E-Commerce Sales & Customer Analysis — Report

## Data cleaning summary
- Raw rows loaded: 6040
- Exact duplicate rows removed: 40
- Cancelled orders removed: 171
- Invalid rows removed (zero/negative quantity or price): 52
- Rows dropped for missing product description: 110
- Country names normalized to 7 consistent values (from inconsistent casing/abbreviations e.g. "UK", "uk", "U.K.")
- Final cleaned row count: 5667

## Key findings
- Total revenue (cleaned data): 994,872.21
- Best month by revenue: 2025-01 (83,663.02)
- Top product by revenue: Portable SSD 1TB (278,214.00)
- Top country by revenue: United States (149,706.53)
- Customers analyzed (RFM): 327
- Segment breakdown: {'Best Customers': 96, 'Low Engagement': 83, 'At Risk': 79, 'Loyal': 69}

## Files produced
- cleaned_transactions.csv
- customer_rfm.csv
- revenue_by_month.png
- top_products_by_revenue.png
- revenue_by_country.png
- rfm_segments.png
