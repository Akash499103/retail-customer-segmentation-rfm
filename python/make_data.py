"""Creates synthetic (practice) retail order data. Run once."""
import numpy as np, pandas as pd
rng = np.random.default_rng(21)
n_c = 2500
cities = ["Delhi", "Mumbai", "Bengaluru", "Hyderabad", "Chennai", "Pune", "Kolkata", "Jaipur"]
cust = pd.DataFrame({"customer_id": [f"C{i:05d}" for i in range(1, n_c + 1)], "city": rng.choice(cities, n_c)})
cats = {"Electronics": (1500, 25000), "Fashion": (400, 3500), "Home": (300, 6000), "Beauty": (150, 1500), "Grocery": (60, 800), "Sports": (500, 7000)}
prod = []
for cat, (lo, hi) in cats.items():
    for k in range(1, 21):
        prod.append([f"P{len(prod)+1:03d}", f"{cat} Item {k}", cat, round(float(rng.uniform(lo, hi)), -1)])
prod = pd.DataFrame(prod, columns=["product_id", "product_name", "category", "unit_price"])
start, end = pd.Timestamp("2025-01-01"), pd.Timestamp("2026-06-30")
rows, inv = [], 0
for cid in cust.customer_id:
    first = start + pd.Timedelta(days=int(rng.integers(0, 480)))
    lifetime = int(rng.choice([60, 150, 300, 540], p=[.25, .3, .3, .15]))   # some customers drift away
    last = min(first + pd.Timedelta(days=lifetime), end)
    n_orders = max(1, int(rng.gamma(1.6, 2.2)))
    dates = sorted(first + pd.to_timedelta(rng.integers(0, max((last - first).days, 1) + 1, n_orders), "D"))
    for d in dates:
        inv += 1
        for _ in range(int(rng.integers(1, 5))):
            p = prod.iloc[int(rng.integers(0, len(prod)))]
            rows.append([f"INV{inv:06d}", cid, d, p.product_id, int(rng.choice([1, 1, 1, 2, 3])), p.unit_price, float(rng.choice([0, 0, 0, .05, .1, .2]))])
s = pd.DataFrame(rows, columns=["invoice_no", "customer_id", "order_date", "product_id", "quantity", "unit_price", "discount"])
# real-world dirt
c = s.sample(int(len(s)*.03), random_state=3).copy(); c["invoice_no"] = "C" + c.invoice_no; c["quantity"] = -c.quantity
s.loc[rng.choice(len(s), int(len(s)*.02), replace=False), "customer_id"] = np.nan
s = pd.concat([s, c, s.sample(60, random_state=4)])
s["order_date"] = pd.to_datetime(s.order_date).dt.strftime("%Y-%m-%d")
cust.to_csv("data/customers_raw.csv", index=False); prod.to_csv("data/products.csv", index=False); s.to_csv("data/sales_raw.csv", index=False)
print(len(s), "rows;", inv, "invoices")
