"""
generate_data.py

Generates a SYNTHETIC, messy e-commerce transactions log for portfolio
practice. This is not real customer or company data -- it is randomly
generated (with a fixed seed for reproducibility) to resemble the kind
of raw, imperfect data a Python/pandas data-cleaning exercise would
realistically encounter: missing customer IDs, duplicate rows,
cancelled orders, inconsistent country name casing, and a few invalid
price/quantity entries.

Run: python generate_data.py
Output: raw_transactions.csv
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(seed=42)

N = 6000

PRODUCTS = [
    ("SKU1001", "Wireless Mouse", 12.99),
    ("SKU1002", "Mechanical Keyboard", 45.50),
    ("SKU1003", "USB-C Hub", 22.00),
    ("SKU1004", "Laptop Stand", 18.75),
    ("SKU1005", "Noise-Cancelling Earbuds", 39.99),
    ("SKU1006", "Webcam 1080p", 27.30),
    ("SKU1007", "Desk Lamp LED", 15.20),
    ("SKU1008", "Portable SSD 1TB", 89.00),
    ("SKU1009", "Bluetooth Speaker", 33.60),
    ("SKU1010", "Ergonomic Chair Cushion", 24.10),
    ("SKU1011", "Phone Tripod", 9.99),
    ("SKU1012", "Cable Organizer Set", 6.50),
]

COUNTRIES_CLEAN = ["Taiwan", "United Kingdom", "Germany", "France", "United States", "Japan", "Australia"]
# messy variants that should get normalized during cleaning
COUNTRY_VARIANTS = {
    "Taiwan": ["Taiwan", "taiwan", "TAIWAN", "Taiwan "],
    "United Kingdom": ["United Kingdom", "UK", "united kingdom", "U.K."],
    "Germany": ["Germany", "germany", "GERMANY"],
    "France": ["France", "france "],
    "United States": ["United States", "USA", "united states", "U.S.A."],
    "Japan": ["Japan", "japan"],
    "Australia": ["Australia", "australia"],
}

rows = []
invoice_counter = 536000
customer_ids = rng.integers(14000, 14999, size=400)

for i in range(N):
    invoice_counter += 1 if i % 3 == 0 else 0
    invoice_no = str(invoice_counter)

    product = PRODUCTS[rng.integers(0, len(PRODUCTS))]
    stock_code, description, unit_price = product

    # occasional missing description
    if rng.random() < 0.02:
        description = np.nan

    quantity = int(rng.integers(1, 12))

    # ~3% cancelled orders -> negative quantity, invoice prefixed with C
    is_cancelled = rng.random() < 0.03
    if is_cancelled:
        invoice_no = "C" + invoice_no
        quantity = -quantity

    # ~1% bad/zero price rows (data entry errors to be cleaned out)
    price = unit_price
    if rng.random() < 0.01:
        price = 0.0

    # random date across a 13-month window
    date = pd.Timestamp("2025-01-01") + pd.to_timedelta(
        int(rng.integers(0, 400)), unit="D"
    ) + pd.to_timedelta(int(rng.integers(0, 1440)), unit="m")

    # ~6% missing CustomerID (guest checkouts)
    customer_id = np.nan if rng.random() < 0.06 else int(customer_ids[rng.integers(0, len(customer_ids))])

    country_clean = COUNTRIES_CLEAN[rng.integers(0, len(COUNTRIES_CLEAN))]
    variants = COUNTRY_VARIANTS[country_clean]
    country_raw = variants[rng.integers(0, len(variants))]

    rows.append({
        "InvoiceNo": invoice_no,
        "StockCode": stock_code,
        "Description": description,
        "Quantity": quantity,
        "InvoiceDate": date,
        "UnitPrice": price,
        "CustomerID": customer_id,
        "Country": country_raw,
    })

df = pd.DataFrame(rows)

# inject a handful of exact duplicate rows, as real logs often have
dupes = df.sample(n=40, random_state=1)
df = pd.concat([df, dupes], ignore_index=True)

df.to_csv("raw_transactions.csv", index=False)
print(f"Generated raw_transactions.csv with {len(df)} rows (synthetic data).")
