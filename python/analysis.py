"""Clean -> RFM segments -> SQL -> campaign test.
Run from the project folder:  python python/analysis.py"""
import sqlite3
import numpy as np, pandas as pd

# 1. Load
s = pd.read_csv("data/sales_raw.csv"); cust = pd.read_csv("data/customers_raw.csv"); prod = pd.read_csv("data/products.csv")

# 2. Clean
n0 = len(s); s = s.drop_duplicates(); print("Duplicate rows removed:", n0 - len(s))
cancel = s.invoice_no.str.startswith("C") | (s.quantity < 0)
print("Cancelled lines removed:", int(cancel.sum()), "(", round(100*cancel.mean(), 1), "% of lines )")
s = s[~cancel]
guest = s.customer_id.isna(); print("Lines with no customer id removed:", int(guest.sum()))
s = s[~guest]
s["order_date"] = pd.to_datetime(s.order_date)
s = s.merge(prod[["product_id", "product_name", "category"]], on="product_id").merge(cust, on="customer_id", how="left")
s["revenue"] = (s.quantity * s.unit_price * (1 - s.discount)).round(2)
s["month"] = s.order_date.dt.strftime("%Y-%m")
s["order_date"] = s.order_date.dt.strftime("%Y-%m-%d")
s.to_csv("output/sales_clean.csv", index=False)

# 3. RFM: Recency (days since last order), Frequency (orders), Monetary (money spent)
snap = pd.to_datetime(s.order_date).max() + pd.Timedelta(days=1)
g = s.groupby("customer_id")
rfm = pd.DataFrame({"recency_days": (snap - pd.to_datetime(g.order_date.max())).dt.days,
                    "frequency": g.invoice_no.nunique(), "monetary": g.revenue.sum().round(2)}).reset_index()
rfm["R"] = pd.qcut(rfm.recency_days, 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F"] = pd.qcut(rfm.frequency.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M"] = pd.qcut(rfm.monetary.rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
def segment(r):
    if r.R >= 4 and r.F >= 4: return "Champions"
    if r.R >= 3 and r.F >= 3: return "Loyal"
    if r.R >= 4 and r.F <= 2: return "New or Promising"
    if r.R <= 2 and r.F >= 3: return "At Risk"
    if r.R == 1 and r.F <= 2: return "Lost"
    return "Need Attention"
rfm["segment"] = rfm.apply(segment, axis=1)
rfm = rfm.merge(cust, on="customer_id")
rfm.to_csv("output/rfm.csv", index=False)
top = rfm.sort_values("monetary", ascending=False).head(int(len(rfm)*.2)).monetary.sum() / rfm.monetary.sum()
print("\nTop 20% customers give", round(100*top, 1), "% of revenue")

# 4. SQL
con = sqlite3.connect("output/retail.db")
s.to_sql("sales_clean", con, if_exists="replace", index=False); rfm.to_sql("rfm", con, if_exists="replace", index=False)
for block in open("sql/queries.sql").read().split("-- name: ")[1:]:
    name, q = block.split("\n", 1)
    r = pd.read_sql(q, con); r.to_csv(f"output/{name}.csv", index=False)
    print("\n==", name, "==\n", r.head(10).to_string(index=False))

# 5. Campaign test: win back At Risk customers
ar = rfm[rfm.segment == "At Risk"]
for resp, disc in [(.05, .10), (.10, .10), (.15, .15)]:
    won = len(ar) * resp; aov = ar.monetary.sum() / ar.frequency.sum()
    print(f"\nAt Risk: {len(ar)} customers. Response {resp:.0%}, discount {disc:.0%} -> extra revenue Rs {won*aov*(1-disc):,.0f}")
