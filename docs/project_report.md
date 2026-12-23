# Project Report — Retail Sales & Customer Analytics

## 1. Problem Statement
Retail managers often see total sales but not *where profit comes from*: which categories,
regions, channels and customer groups create value, and whether discounts help or hurt.
This project builds a small analytics system that turns order-level data into KPIs,
segment insights and clear business recommendations.

## 2. Dataset
- 3,000 synthetic orders across one year (generated with a fixed seed for reproducibility).
- Fields: order date, customer, segment, region, city, channel, category, product,
  quantity, unit price, discount, revenue, cost, profit, return flag, rating, payment method.
- The data intentionally includes festive-season demand peaks, online/store differences,
  category-level cost ratios and discount effects so the analysis has real patterns to find.

## 3. Method
1. **Data generation** (`src/generate_data.py`) with NumPy/Pandas.
2. **Cleaning & validation**: duplicate order removal, numeric type checks, missing-value handling.
3. **KPI calculation**: revenue, profit, margin, AOV, return rate, rating, online share.
4. **Breakdowns**: monthly trend, category, region, channel, top products, discount impact.
5. **SQL analysis** in SQLite: city ranking, payment mix, loss-making orders (see `sql/queries.sql`).
6. **RFM segmentation**: Recency, Frequency and Monetary value classify customers into
   Champions, Loyal, Regular, New/One-time and At Risk.
7. **Visualisation & reporting**: Matplotlib charts, an HTML dashboard and a Markdown insights report.

## 4. Findings (see reports/insights_report.md for live numbers)
- Revenue is concentrated in a few categories and regions; margin leaders differ from revenue leaders.
- Demand peaks seasonally, so inventory and staffing should be planned ahead of the peak month.
- Deeper discounts compress profit margin, so blanket promotions should be replaced with targeted offers.
- A small group of high-value repeat customers contributes a disproportionate share of revenue.
- Online orders show a different return pattern from store orders and need separate monitoring.

## 5. Recommendations
- Protect high-margin categories with bundles/loyalty benefits instead of heavy discounting.
- Run win-back campaigns for At Risk customers and second-purchase offers for one-time buyers.
- Forecast festive demand for stock, delivery capacity and campaign budgets.
- Review return reasons by category/channel before increasing advertising spend.
- Review the KPI dashboard weekly: revenue, margin, AOV, return rate and repeat-customer rate.

## 6. Limitations & Future Work
- Synthetic data: patterns are realistic but not from a real company.
- Future work: connect a real CSV/API, add forecasting (moving average/Prophet),
  cohort retention analysis, and publish the dashboard with Streamlit or Power BI.
