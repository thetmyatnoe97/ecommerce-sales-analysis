# E-Commerce Sales & Customer Analysis

A Python/pandas project that cleans a messy e-commerce transactions log and
analyzes revenue trends, top products, and customer segments (RFM).

## About the data

`generate_data.py` produces a **synthetic** transactions log (`raw_transactions.csv`)
built to resemble real-world retail data: missing customer IDs, duplicate rows,
cancelled orders, inconsistent country-name formatting, and a few invalid
price/quantity entries. It is not real customer or company data — it's
deliberately "messy" so the cleaning step in `analysis.py` reflects the kind
of work a real dataset would require.

## What the analysis does

1. **Cleans the data**: removes duplicates, cancelled orders, invalid
   (zero/negative) price or quantity rows, rows with missing product
   descriptions, and normalizes inconsistent country-name formatting.
2. **Revenue analysis**: monthly revenue trend, top 10 products by revenue,
   revenue by country.
3. **Customer segmentation (RFM)**: computes Recency, Frequency, and
   Monetary scores per customer and buckets them into segments (Best
   Customers, Loyal, At Risk, Low Engagement).
4. **Outputs**: cleaned CSV, per-customer RFM CSV, four charts (PNG), and a
   written summary report (`report.md`).

## How to run

```bash
pip install -r requirements.txt
python generate_data.py   # creates raw_transactions.csv
python analysis.py        # cleans data, runs analysis, saves charts + report.md
```

## Tools

Python, pandas, NumPy, Matplotlib. Built with AI-assisted development
(Claude) for scaffolding and review, in line with an AI-first engineering
workflow.

## Files

- `generate_data.py` — generates the synthetic raw dataset
- `analysis.py` — cleaning + analysis + chart generation
- `report.md` — written summary of cleaning steps and key findings
- `revenue_by_month.png`, `top_products_by_revenue.png`,
  `revenue_by_country.png`, `rfm_segments.png` — output charts
