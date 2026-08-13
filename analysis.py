"""
analysis.py

Cleans the raw synthetic e-commerce transactions log and produces:
  - cleaned_transactions.csv
  - revenue_by_month.png
  - top_products_by_revenue.png
  - revenue_by_country.png
  - rfm_segments.png
  - report.md  (written summary of cleaning steps + key findings)

Run: python analysis.py   (after generate_data.py)
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

pd.set_option("display.width", 120)

# ---------------------------------------------------------------
# 1. Load
# ---------------------------------------------------------------
raw = pd.read_csv("raw_transactions.csv", parse_dates=["InvoiceDate"])
n_raw = len(raw)

# ---------------------------------------------------------------
# 2. Clean
# ---------------------------------------------------------------
df = raw.copy()

# 2a. drop exact duplicate rows
n_before = len(df)
df = df.drop_duplicates()
n_dupes_removed = n_before - len(df)

# 2b. remove cancelled orders (InvoiceNo starting with 'C', negative Quantity)
n_before = len(df)
df = df[~df["InvoiceNo"].astype(str).str.startswith("C")]
n_cancelled_removed = n_before - len(df)

# 2c. remove invalid rows: non-positive quantity or price
n_before = len(df)
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)]
n_invalid_removed = n_before - len(df)

# 2d. normalize country names (strip, title-case, fix known aliases)
alias_map = {
    "uk": "United Kingdom",
    "u.k.": "United Kingdom",
    "usa": "United States",
    "u.s.a.": "United States",
}
def normalize_country(c):
    c = str(c).strip()
    key = c.lower()
    if key in alias_map:
        return alias_map[key]
    return c.title() if key != "united kingdom" else "United Kingdom"

df["Country"] = df["Country"].apply(normalize_country)

# 2e. drop rows with missing Description (can't analyze product performance without it)
n_before = len(df)
df = df.dropna(subset=["Description"])
n_missing_desc_removed = n_before - len(df)

# 2f. keep rows with missing CustomerID for revenue analysis, but flag them
#     (they're excluded from the customer-level RFM analysis below)
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

df.to_csv("cleaned_transactions.csv", index=False)

# ---------------------------------------------------------------
# 3. Analysis: revenue by month
# ---------------------------------------------------------------
df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
monthly_revenue = df.groupby("Month")["TotalPrice"].sum().sort_index()

plt.figure(figsize=(9, 4.5))
monthly_revenue.plot(kind="line", marker="o", color="#1F4E79")
plt.title("Monthly Revenue")
plt.ylabel("Revenue")
plt.xlabel("Month")
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("revenue_by_month.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 4. Analysis: top products by revenue
# ---------------------------------------------------------------
top_products = (
    df.groupby("Description")["TotalPrice"].sum().sort_values(ascending=False).head(10)
)

plt.figure(figsize=(9, 5))
top_products.sort_values().plot(kind="barh", color="#2E75B6")
plt.title("Top 10 Products by Revenue")
plt.xlabel("Revenue")
plt.tight_layout()
plt.savefig("top_products_by_revenue.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 5. Analysis: revenue by country
# ---------------------------------------------------------------
revenue_by_country = df.groupby("Country")["TotalPrice"].sum().sort_values(ascending=False)

plt.figure(figsize=(8, 4.5))
revenue_by_country.plot(kind="bar", color="#4472C4")
plt.title("Revenue by Country")
plt.ylabel("Revenue")
plt.xticks(rotation=30, ha="right")
plt.tight_layout()
plt.savefig("revenue_by_country.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 6. Analysis: RFM customer segmentation
# ---------------------------------------------------------------
cust = df.dropna(subset=["CustomerID"]).copy()
cust["CustomerID"] = cust["CustomerID"].astype(int)

snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = cust.groupby("CustomerID").agg(
    Recency=("InvoiceDate", lambda x: (snapshot_date - x.max()).days),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("TotalPrice", "sum"),
).reset_index()

# quantile-based scoring (1 = worst, 4 = best)
rfm["R_score"] = pd.qcut(rfm["Recency"], 4, labels=[4, 3, 2, 1]).astype(int)
rfm["F_score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["M_score"] = pd.qcut(rfm["Monetary"], 4, labels=[1, 2, 3, 4]).astype(int)
rfm["RFM_score"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

def segment(row):
    if row["RFM_score"] >= 10:
        return "Best Customers"
    elif row["RFM_score"] >= 8:
        return "Loyal"
    elif row["RFM_score"] >= 6:
        return "At Risk"
    else:
        return "Low Engagement"

rfm["Segment"] = rfm.apply(segment, axis=1)
rfm.to_csv("customer_rfm.csv", index=False)

segment_counts = rfm["Segment"].value_counts()

plt.figure(figsize=(6, 4.5))
segment_counts.plot(kind="bar", color="#8FAADC")
plt.title("Customer Segments (RFM)")
plt.ylabel("Number of Customers")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig("rfm_segments.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 7. Write report
# ---------------------------------------------------------------
report = f"""# E-Commerce Sales & Customer Analysis — Report

## Data cleaning summary
- Raw rows loaded: {n_raw}
- Exact duplicate rows removed: {n_dupes_removed}
- Cancelled orders removed: {n_cancelled_removed}
- Invalid rows removed (zero/negative quantity or price): {n_invalid_removed}
- Rows dropped for missing product description: {n_missing_desc_removed}
- Country names normalized to {df['Country'].nunique()} consistent values (from inconsistent casing/abbreviations e.g. "UK", "uk", "U.K.")
- Final cleaned row count: {len(df)}

## Key findings
- Total revenue (cleaned data): {df['TotalPrice'].sum():,.2f}
- Best month by revenue: {monthly_revenue.idxmax()} ({monthly_revenue.max():,.2f})
- Top product by revenue: {top_products.index[0]} ({top_products.iloc[0]:,.2f})
- Top country by revenue: {revenue_by_country.index[0]} ({revenue_by_country.iloc[0]:,.2f})
- Customers analyzed (RFM): {len(rfm)}
- Segment breakdown: {segment_counts.to_dict()}

## Files produced
- cleaned_transactions.csv
- customer_rfm.csv
- revenue_by_month.png
- top_products_by_revenue.png
- revenue_by_country.png
- rfm_segments.png
"""

with open("report.md", "w") as f:
    f.write(report)

print(report)
