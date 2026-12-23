"""Basic checks that the analysis produced sane outputs.
Run after src/analysis.py:  python tests/test_analysis_outputs.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

data = pd.read_csv(ROOT / "data" / "retail_sales.csv")
assert len(data) == 3000, "dataset should contain 3,000 orders"
assert data["order_id"].is_unique, "order_id must be unique"

kpi = pd.read_csv(ROOT / "reports" / "kpi_summary.csv").iloc[0]
assert kpi["total_orders"] == 3000
assert kpi["total_revenue"] > 0 and kpi["average_order_value"] > 0
assert 0 <= kpi["return_rate_pct"] <= 100

for name in ["monthly_trend.csv", "category_performance.csv", "customer_segments.csv",
             "monthly_revenue_trend.png", "insights_report.md"]:
    assert (ROOT / "reports" / name).exists(), f"missing reports/{name}"
assert (ROOT / "dashboard.html").exists(), "missing dashboard.html"
print("All checks passed.")
