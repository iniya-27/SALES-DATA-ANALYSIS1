"""Generate 12 monthly sales CSV files (one per month of 2024).

The data is synthetic, but it deliberately includes real-world mess:
missing rows, repeated header rows and duplicates, so the cleaning
step in the analysis has something meaningful to do.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
OUT = Path(__file__).resolve().parent.parent / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

PRODUCTS = {  # name: (price in INR, popularity weight)
    "Wireless Earbuds": (2499, 0.18), "USB-C Cable": (299, 0.22),
    "Phone Case": (399, 0.16), "Power Bank": (1499, 0.10),
    "Smart Watch": (4999, 0.06), "Bluetooth Speaker": (1999, 0.08),
    "Laptop Stand": (1299, 0.05), "Mechanical Keyboard": (3499, 0.04),
    "Gaming Mouse": (1799, 0.05), "Monitor 24-inch": (11999, 0.03),
    "Webcam HD": (2199, 0.03),
}
CITIES = {"Chennai": 0.22, "Bengaluru": 0.22, "Mumbai": 0.20, "Hyderabad": 0.13,
          "Delhi": 0.13, "Madurai": 0.05, "Thoothukudi": 0.05}
# seasonality: festive Q4 boost (Oct-Dec), small summer dip
MONTH_ORDERS = [900, 850, 950, 980, 900, 870, 930, 1000, 1050, 1350, 1700, 2000]

names, probs = zip(*[(k, v[1]) for k, v in PRODUCTS.items()])
probs = np.array(probs) / sum(probs)
cities, cprobs = list(CITIES), np.array(list(CITIES.values()))
cprobs = cprobs / cprobs.sum()
order_id = 100000
HOUR_W = np.array([1,1,1,1,1,2,3,4,5,5,5,5,6,5,5,5,5,6,7,8,8,6,4,2], dtype=float)

for m, n in enumerate(MONTH_ORDERS, start=1):
    days = pd.Period(f"2024-{m:02d}").days_in_month
    prod = rng.choice(names, n, p=probs)
    qty = rng.choice([1, 2, 3, 4], n, p=[0.75, 0.15, 0.07, 0.03])
    ts = pd.to_datetime(f"2024-{m:02d}-01") + pd.to_timedelta(
        rng.integers(0, days * 24 * 60, n), unit="m")
    # evening-heavy ordering pattern
    hours = rng.choice(24, n, p=HOUR_W / HOUR_W.sum())
    ts = ts.normalize() + pd.to_timedelta(hours, unit="h") + pd.to_timedelta(rng.integers(0, 60, n), unit="m")
    city = rng.choice(cities, n, p=cprobs)
    df = pd.DataFrame({
        "Order ID": np.arange(order_id, order_id + n),
        "Product": prod,
        "Quantity Ordered": qty,
        "Price Each": [PRODUCTS[p][0] for p in prod],
        "Order Date": ts.strftime("%m/%d/%y %H:%M"),
        "Purchase Address": [f"{rng.integers(1,999)} Main St, {c}, India" for c in city],
    })
    order_id += n
    # --- inject mess ---
    df = df.astype(object)
    blank = rng.choice(n, size=max(3, n // 150), replace=False)
    df.loc[blank] = np.nan                                   # fully empty rows
    for i in rng.choice(n, 2, replace=False):                # repeated header rows
        df.loc[i] = df.columns.tolist()
    df = pd.concat([df, df.sample(3, random_state=m)])       # a few duplicates
    df.to_csv(OUT / f"Sales_{pd.Timestamp(2024, m, 1):%B}_2024.csv", index=False)

print(f"Generated {len(list(OUT.glob('*.csv')))} files in {OUT}")
