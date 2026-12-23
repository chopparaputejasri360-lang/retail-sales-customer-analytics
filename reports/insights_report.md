# Retail Sales & Customer Analytics — Insights Report

> Dataset: 3,000 synthetic retail orders from 2025-01-01 to 2025-12-31.
> This is a portfolio/learning project; the data is generated, not real company data.

## KPI Summary
| KPI | Value |
|---|---:|
| Total orders | 3,000 |
| Unique customers | 732 |
| Total revenue | ₹1.11 Cr |
| Total profit | ₹34.48 Lakh |
| Profit margin | 31.0% |
| Average order value | ₹3,708 |
| Return rate | 4.6% |
| Average rating | 4.08 / 5 |
| Online revenue share | 61.6% |

## Key Findings
1. **Electronics** is the largest revenue category (₹37.50 Lakh),
   while **Beauty** has the strongest margin (47.8%).
2. **South** contributes the most revenue (34.2% share),
   so regional campaigns should protect this base while testing growth offers in smaller regions.
3. The strongest month was **October 2025** with ₹13.28 Lakh revenue,
   showing clear seasonal demand that inventory and staffing should plan for.
4. Deep discounts (25%+) cover 143 orders; compare their margin in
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
