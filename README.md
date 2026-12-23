# Retail Sales & Customer Analytics

A business analytics portfolio project that analyses retail orders to answer practical
business questions: Which categories and regions drive revenue? How do discounts affect
profit margin? Which customers should receive retention offers? When does demand peak?

**Tools:** Python, Pandas, NumPy, Matplotlib, SQL (SQLite), HTML/CSS dashboard

> The dataset is synthetic (generated for learning/portfolio use), with realistic Indian
> cities, categories, channels, discounts, returns and seasonal demand.

## Business Questions Answered
1. What are the headline KPIs — revenue, profit, margin, AOV, return rate and rating?
2. Which product categories earn the most revenue, and which earn the best margin?
3. Which regions and cities should marketing prioritise?
4. How does discount depth affect profit margin?
5. Which customers are Champions, Loyal, At Risk or one-time buyers (RFM segmentation)?
6. How does online vs store performance compare?

## How to Run
```bash
pip install -r requirements.txt
python src/generate_data.py   # optional: regenerate the synthetic dataset
python src/analysis.py        # KPIs, charts, SQL outputs, report, dashboard
```
Then open `dashboard.html` in a browser and read `reports/insights_report.md`.
For GitHub Pages, `index.html` at the repository root serves the same dashboard
as the live landing page.

## Project Structure
```text
Retail_Sales_Customer_Analytics/
├── dashboard.html                  # visual KPI dashboard (generated)
├── data/retail_sales.csv           # 3,000 synthetic orders
├── src/generate_data.py            # reproducible data generation (seed = 42)
├── src/analysis.py                 # cleaning, KPIs, RFM, SQL, charts, report
├── sql/queries.sql                 # standalone business SQL queries
├── reports/                        # generated CSVs, charts, SQLite DB, insights
├── docs/project_report.md          # problem, method, findings, recommendations
├── docs/interview_questions.md     # viva / interview preparation
├── docs/resume_bullets.md          # ready-to-use resume lines
├── notebooks/exploration.ipynb     # quick exploratory notebook
└── tests/test_analysis_outputs.py  # basic output checks
```

## Key Outputs
- `reports/kpi_summary.csv` — headline KPIs
- `reports/monthly_trend.csv`, `category_performance.csv`, `region_performance.csv`
- `reports/discount_impact.csv` — discount vs margin analysis
- `reports/customer_rfm.csv`, `customer_segments.csv` — RFM segmentation
- `reports/sql_*.csv` — SQL query results; `reports/retail_analytics.db` — SQLite database
- `reports/*.png` — charts used in the dashboard

## Skills Demonstrated
Data cleaning, KPI design, exploratory data analysis, SQL aggregation, customer
segmentation (RFM), data visualisation, insight writing and business recommendations.
