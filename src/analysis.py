"""Retail Sales & Customer Analytics.

Reads data/retail_sales.csv, cleans it, calculates business KPIs,
runs SQL analysis in SQLite, creates charts, a Markdown report and
an HTML dashboard.

Run from the project root:
    python src/analysis.py
"""
from pathlib import Path
import sqlite3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "retail_sales.csv"
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)
plt.rcParams.update({"figure.figsize": (9, 4.8), "axes.titlesize": 13, "axes.labelsize": 11})
COLORS = ["#2563eb", "#f59e0b", "#10b981", "#ef4444", "#8b5cf6", "#06b6d4"]


def inr(value: float) -> str:
    if abs(value) >= 1e7:
        return f"₹{value / 1e7:.2f} Cr"
    if abs(value) >= 1e5:
        return f"₹{value / 1e5:.2f} Lakh"
    return f"₹{value:,.0f}"


def save_chart(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(REPORTS / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    df = pd.read_csv(DATA, parse_dates=["order_date"])
    # --- Data cleaning / quality checks ---
    df = df.drop_duplicates(subset="order_id").copy()
    df["revenue"] = pd.to_numeric(df["revenue"], errors="coerce")
    df["profit"] = pd.to_numeric(df["profit"], errors="coerce")
    df = df.dropna(subset=["order_date", "revenue", "profit"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    df["profit_margin_pct"] = df["profit"] / df["revenue"] * 100

    # --- KPI summary ---
    kpis = {
        "total_orders": len(df),
        "unique_customers": df["customer_id"].nunique(),
        "total_revenue": df["revenue"].sum(),
        "total_profit": df["profit"].sum(),
        "profit_margin_pct": df["profit"].sum() / df["revenue"].sum() * 100,
        "average_order_value": df["revenue"].mean(),
        "return_rate_pct": df["returned"].mean() * 100,
        "average_rating": df["rating"].mean(),
        "online_revenue_share_pct": df.loc[df["channel"] == "Online", "revenue"].sum() / df["revenue"].sum() * 100,
    }
    pd.DataFrame([kpis]).round(2).to_csv(REPORTS / "kpi_summary.csv", index=False)

    # --- Business breakdowns ---
    monthly = df.groupby("month").agg(orders=("order_id", "count"), revenue=("revenue", "sum"),
                                      profit=("profit", "sum")).reset_index()
    monthly["revenue_growth_pct"] = monthly["revenue"].pct_change() * 100
    category = (df.groupby("category")
                  .agg(orders=("order_id", "count"), revenue=("revenue", "sum"), profit=("profit", "sum"),
                       avg_rating=("rating", "mean"), return_rate_pct=("returned", lambda s: s.mean() * 100))
                  .assign(margin_pct=lambda x: x["profit"] / x["revenue"] * 100)
                  .sort_values("revenue", ascending=False).reset_index())
    region = (df.groupby("region")
                .agg(orders=("order_id", "count"), revenue=("revenue", "sum"), profit=("profit", "sum"))
                .assign(margin_pct=lambda x: x["profit"] / x["revenue"] * 100,
                        revenue_share_pct=lambda x: x["revenue"] / x["revenue"].sum() * 100)
                .sort_values("revenue", ascending=False).reset_index())
    channel = (df.groupby("channel")
                 .agg(orders=("order_id", "count"), revenue=("revenue", "sum"), profit=("profit", "sum"),
                      avg_order_value=("revenue", "mean"),
                      return_rate_pct=("returned", lambda s: s.mean() * 100)).reset_index())
    top_products = (df.groupby(["category", "product"])
                      .agg(orders=("order_id", "count"), units=("quantity", "sum"),
                           revenue=("revenue", "sum"), profit=("profit", "sum"))
                      .sort_values("revenue", ascending=False).head(10).reset_index())
    discount = (df.groupby("discount_pct")
                  .agg(orders=("order_id", "count"), revenue=("revenue", "sum"), profit=("profit", "sum"),
                       avg_order_value=("revenue", "mean"))
                  .assign(margin_pct=lambda x: x["profit"] / x["revenue"] * 100).reset_index())

    # --- RFM-style customer segmentation ---
    snapshot = df["order_date"].max() + pd.Timedelta(days=1)
    rfm = df.groupby("customer_id").agg(
        last_order=("order_date", "max"), frequency=("order_id", "count"),
        monetary=("revenue", "sum"), avg_rating=("rating", "mean")).reset_index()
    rfm["recency_days"] = (snapshot - rfm["last_order"]).dt.days

    def segment(row):
        if row["frequency"] >= 6 and row["monetary"] >= rfm["monetary"].quantile(0.80):
            return "Champions"
        if row["recency_days"] <= 60 and row["frequency"] >= 3:
            return "Loyal"
        if row["recency_days"] > 180:
            return "At Risk"
        if row["frequency"] == 1:
            return "New / One-time"
        return "Regular"

    rfm["rfm_segment"] = rfm.apply(segment, axis=1)
    segment_summary = (rfm.groupby("rfm_segment")
                         .agg(customers=("customer_id", "count"), revenue=("monetary", "sum"),
                              avg_orders=("frequency", "mean"), avg_recency_days=("recency_days", "mean"))
                         .sort_values("revenue", ascending=False).reset_index())

    for name, frame in [("monthly_trend", monthly), ("category_performance", category),
                        ("region_performance", region), ("channel_performance", channel),
                        ("top_products", top_products), ("discount_impact", discount),
                        ("customer_segments", segment_summary)]:
        frame.round(2).to_csv(REPORTS / f"{name}.csv", index=False)
    rfm.round(2).to_csv(REPORTS / "customer_rfm.csv", index=False)

    # --- SQL analysis (SQLite) ---
    sql_df = df.drop(columns=["month"]).copy()
    sql_df["order_date"] = sql_df["order_date"].dt.date.astype(str)
    with sqlite3.connect(REPORTS / "retail_analytics.db") as conn:
        sql_df.to_sql("sales", conn, if_exists="replace", index=False)
        queries = {
            "sql_top_cities": """
                SELECT city, region, COUNT(*) AS orders, ROUND(SUM(revenue),2) AS revenue,
                       ROUND(SUM(profit),2) AS profit
                FROM sales GROUP BY city, region ORDER BY revenue DESC LIMIT 10""",
            "sql_payment_mix": """
                SELECT payment_method, COUNT(*) AS orders, ROUND(SUM(revenue),2) AS revenue,
                       ROUND(100.0*SUM(revenue)/(SELECT SUM(revenue) FROM sales),2) AS revenue_share_pct
                FROM sales GROUP BY payment_method ORDER BY revenue DESC""",
            "sql_loss_making_orders": """
                SELECT category, COUNT(*) AS loss_orders, ROUND(SUM(profit),2) AS total_loss
                FROM sales WHERE profit < 0 GROUP BY category ORDER BY total_loss ASC""",
        }
        for name, query in queries.items():
            pd.read_sql_query(query, conn).to_csv(REPORTS / f"{name}.csv", index=False)

    # --- Charts ---
    fig, ax = plt.subplots()
    ax.plot(monthly["month"], monthly["revenue"] / 1e5, marker="o", color=COLORS[0], linewidth=2.5)
    ax.fill_between(monthly["month"], monthly["revenue"] / 1e5, alpha=0.12, color=COLORS[0])
    ax.set(title="Monthly Revenue Trend", xlabel="Month", ylabel="Revenue (₹ lakh)")
    ax.grid(alpha=0.25); fig.autofmt_xdate(rotation=35)
    save_chart(fig, "monthly_revenue_trend.png")

    fig, ax = plt.subplots()
    ax.barh(category["category"], category["revenue"] / 1e5, color=COLORS)
    ax.set(title="Revenue by Category", xlabel="Revenue (₹ lakh)"); ax.invert_yaxis(); ax.grid(axis="x", alpha=0.25)
    save_chart(fig, "revenue_by_category.png")

    fig, ax = plt.subplots()
    ax.bar(region["region"], region["revenue"] / 1e5, color=COLORS)
    ax.set(title="Revenue by Region", ylabel="Revenue (₹ lakh)"); ax.grid(axis="y", alpha=0.25)
    save_chart(fig, "revenue_by_region.png")

    fig, ax = plt.subplots()
    ax.bar(discount["discount_pct"].astype(str) + "%", discount["margin_pct"], color=COLORS[1])
    ax.axhline(0, color="#374151", linewidth=1)
    ax.set(title="Profit Margin by Discount Level", xlabel="Discount", ylabel="Profit margin (%)")
    ax.grid(axis="y", alpha=0.25)
    save_chart(fig, "discount_vs_margin.png")

    # --- Insights report ---
    best_month = monthly.loc[monthly["revenue"].idxmax()]
    best_category = category.iloc[0]
    best_margin = category.loc[category["margin_pct"].idxmax()]
    best_region = region.iloc[0]
    high_discount = discount[discount["discount_pct"] >= 25]
    report = f"""# Retail Sales & Customer Analytics — Insights Report

> Dataset: {len(df):,} synthetic retail orders from {df['order_date'].min().date()} to {df['order_date'].max().date()}.
> This is a portfolio/learning project; the data is generated, not real company data.

## KPI Summary
| KPI | Value |
|---|---:|
| Total orders | {kpis['total_orders']:,} |
| Unique customers | {kpis['unique_customers']:,} |
| Total revenue | {inr(kpis['total_revenue'])} |
| Total profit | {inr(kpis['total_profit'])} |
| Profit margin | {kpis['profit_margin_pct']:.1f}% |
| Average order value | {inr(kpis['average_order_value'])} |
| Return rate | {kpis['return_rate_pct']:.1f}% |
| Average rating | {kpis['average_rating']:.2f} / 5 |
| Online revenue share | {kpis['online_revenue_share_pct']:.1f}% |

## Key Findings
1. **{best_category['category']}** is the largest revenue category ({inr(best_category['revenue'])}),
   while **{best_margin['category']}** has the strongest margin ({best_margin['margin_pct']:.1f}%).
2. **{best_region['region']}** contributes the most revenue ({best_region['revenue_share_pct']:.1f}% share),
   so regional campaigns should protect this base while testing growth offers in smaller regions.
3. The strongest month was **{best_month['month'].strftime('%B %Y')}** with {inr(best_month['revenue'])} revenue,
   showing clear seasonal demand that inventory and staffing should plan for.
4. Deep discounts (25%+) cover {int(high_discount['orders'].sum()):,} orders; compare their margin in
   `discount_impact.csv` before running blanket promotions.
5. RFM segmentation separates Champions/Loyal customers from At Risk and one-time buyers,
   enabling targeted retention offers instead of equal discounts for everyone.

## Business Recommendations
- Protect high-margin categories with bundles and loyalty offers rather than heavy discounting.
- Use festive-season demand forecasts for inventory, delivery capacity and campaign timing.
- Send win-back offers to At Risk customers and second-purchase offers to one-time buyers.
- Investigate return reasons in the channel/category with the highest return rate before scaling ads.
- Track revenue, margin, AOV, return rate and repeat rate weekly in one dashboard.

## Files Produced
CSV summaries, SQL outputs, charts, an SQLite database and `dashboard.html` are generated in this project.
"""
    (REPORTS / "insights_report.md").write_text(report, encoding="utf-8")

    # --- HTML dashboard ---
    cards = "".join(
        f'<div class="card"><span>{label}</span><strong>{value}</strong></div>'
        for label, value in [
            ("Revenue", inr(kpis["total_revenue"])), ("Profit", inr(kpis["total_profit"])),
            ("Orders", f"{kpis['total_orders']:,}"), ("Customers", f"{kpis['unique_customers']:,}"),
            ("Avg. Order Value", inr(kpis["average_order_value"])),
            ("Profit Margin", f"{kpis['profit_margin_pct']:.1f}%"),
            ("Return Rate", f"{kpis['return_rate_pct']:.1f}%"),
            ("Avg. Rating", f"{kpis['average_rating']:.2f} / 5"),
        ])
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Retail Sales & Customer Analytics Dashboard</title>
<style>
body{{font-family:Arial,sans-serif;background:#f3f6fb;color:#172033;margin:0;padding:28px}}
h1{{margin:0 0 6px}} .sub{{color:#5b6b82;margin-bottom:22px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px}}
.card,.panel{{background:white;border-radius:14px;padding:18px;box-shadow:0 3px 14px #00000012}}
.card span{{display:block;color:#64748b;font-size:13px}} .card strong{{font-size:25px}}
.panels{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin-top:16px}}
img{{width:100%;height:auto}} table{{width:100%;border-collapse:collapse;font-size:14px}}
th,td{{padding:8px;border-bottom:1px solid #e5eaf2;text-align:left}}
</style></head><body>
<h1>Retail Sales &amp; Customer Analytics</h1>
<p class="sub">Synthetic portfolio dataset · {len(df):,} orders · Python, Pandas, SQL (SQLite), Matplotlib</p>
<section class="grid">{cards}</section>
<section class="panels">
<div class="panel"><img src="reports/monthly_revenue_trend.png" alt="Monthly revenue trend"></div>
<div class="panel"><img src="reports/revenue_by_category.png" alt="Revenue by category"></div>
<div class="panel"><img src="reports/revenue_by_region.png" alt="Revenue by region"></div>
<div class="panel"><img src="reports/discount_vs_margin.png" alt="Discount versus margin"></div>
<div class="panel"><h2>Top Products</h2>{top_products.head(5).to_html(index=False, border=0)}</div>
<div class="panel"><h2>Customer Segments (RFM)</h2>{segment_summary.to_html(index=False, border=0)}</div>
</section></body></html>"""
    (ROOT / "dashboard.html").write_text(html, encoding="utf-8")
    print(f"Done. Revenue={inr(kpis['total_revenue'])}, Profit={inr(kpis['total_profit'])}, Orders={len(df):,}")
    print(f"Dashboard: {ROOT / 'dashboard.html'}")
    print(f"Report:    {REPORTS / 'insights_report.md'}")


if __name__ == "__main__":
    main()
