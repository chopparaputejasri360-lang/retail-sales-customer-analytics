"""Generate a realistic synthetic retail sales dataset.

The dataset is synthetic and created only for learning / portfolio use.
Run:  python src/generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "retail_sales.csv"
rng = np.random.default_rng(42)

N = 3000
start = pd.Timestamp("2025-01-01")
# Weighted dates create festive-season peaks (Oct-Nov) and a mild growth trend.
days = np.arange(365)
weights = 1 + 0.35 * np.exp(-((days - 300) ** 2) / (2 * 25**2)) + days / 365 * 0.25
weights = weights / weights.sum()
order_dates = start + pd.to_timedelta(rng.choice(days, size=N, p=weights), unit="D")

catalog = {
    "Electronics": [("Wireless Earbuds", 2499), ("Smart Watch", 4999), ("Bluetooth Speaker", 1999), ("Laptop Stand", 1299)],
    "Fashion": [("Running Shoes", 2999), ("Cotton T-Shirt", 799), ("Denim Jacket", 2199), ("Handbag", 1799)],
    "Home & Kitchen": [("Air Fryer", 6499), ("Mixer Grinder", 3499), ("Dinner Set", 1899), ("LED Lamp", 999)],
    "Beauty": [("Face Serum", 899), ("Hair Dryer", 1599), ("Lipstick Set", 649), ("Sunscreen", 499)],
    "Sports": [("Yoga Mat", 999), ("Dumbbell Set", 2499), ("Cricket Bat", 1799), ("Water Bottle", 599)],
    "Grocery": [("Organic Rice 5kg", 549), ("Almonds 500g", 699), ("Coffee Powder", 449), ("Olive Oil 1L", 899)],
}
categories = list(catalog)
cat_probs = [0.26, 0.22, 0.17, 0.13, 0.10, 0.12]
regions = {
    "South": ["Hyderabad", "Bengaluru", "Chennai", "Vijayawada"],
    "North": ["Delhi", "Jaipur", "Lucknow", "Chandigarh"],
    "West": ["Mumbai", "Pune", "Ahmedabad", "Surat"],
    "East": ["Kolkata", "Patna", "Bhubaneswar", "Guwahati"],
    "Central": ["Indore", "Bhopal", "Nagpur", "Raipur"],
}
region_names = list(regions)
segments = ["Regular", "Premium", "New", "Occasional"]

rows = []
for i in range(N):
    category = rng.choice(categories, p=cat_probs)
    product, base_price = catalog[category][rng.integers(0, len(catalog[category]))]
    region = rng.choice(region_names, p=[0.34, 0.24, 0.22, 0.11, 0.09])
    city = rng.choice(regions[region])
    channel = rng.choice(["Online", "Store"], p=[0.62, 0.38])
    segment = rng.choice(segments, p=[0.42, 0.20, 0.23, 0.15])
    quantity = int(rng.choice([1, 1, 1, 2, 2, 3, 4]))
    unit_price = round(base_price * rng.normal(1.0, 0.06), 2)
    discount_pct = int(rng.choice([0, 0, 5, 10, 10, 15, 20, 25, 30],
                                   p=[0.22, 0.10, 0.16, 0.20, 0.08, 0.12, 0.07, 0.03, 0.02]))
    gross = unit_price * quantity
    revenue = gross * (1 - discount_pct / 100)
    cost_ratio = {"Electronics": 0.72, "Fashion": 0.55, "Home & Kitchen": 0.62,
                  "Beauty": 0.48, "Sports": 0.58, "Grocery": 0.78}[category]
    cost = gross * cost_ratio * rng.normal(1.0, 0.03)
    returned = int(rng.random() < (0.055 if channel == "Online" else 0.028))
    rating = int(np.clip(round(rng.normal(4.15 - discount_pct / 250, 0.75)), 1, 5))
    rows.append({
        "order_id": f"ORD{100001 + i}",
        "order_date": order_dates[i].date().isoformat(),
        "customer_id": f"CUST{rng.integers(1000, 1750)}",
        "customer_segment": segment,
        "region": region,
        "city": city,
        "channel": channel,
        "category": category,
        "product": product,
        "quantity": quantity,
        "unit_price": unit_price,
        "discount_pct": discount_pct,
        "revenue": round(revenue, 2),
        "cost": round(cost, 2),
        "profit": round(revenue - cost, 2),
        "returned": returned,
        "rating": rating,
        "payment_method": rng.choice(["UPI", "Card", "Cash", "Net Banking"], p=[0.48, 0.30, 0.12, 0.10]),
    })

df = pd.DataFrame(rows).sort_values("order_date").reset_index(drop=True)
OUT.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT, index=False)
print(f"Saved {len(df):,} rows to {OUT}")
