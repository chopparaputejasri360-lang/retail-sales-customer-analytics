# Interview / Viva Preparation

**Q1. What business problem does this project solve?**
It shows where retail revenue and profit actually come from — by category, region, channel,
discount level and customer segment — so managers can target offers instead of discounting blindly.

**Q2. Why did you use synthetic data?**
Real company sales data is private. I generated realistic data with seasonality, category cost
ratios, discounts and returns, using a fixed seed so results are reproducible.

**Q3. What KPIs did you track and why?**
Revenue and profit for scale, profit margin for efficiency, average order value for basket size,
return rate for quality/logistics issues, rating for satisfaction, and online share for channel mix.

**Q4. What is RFM segmentation?**
Customers are scored by Recency (days since last order), Frequency (number of orders) and
Monetary value (total spend). I grouped them into Champions, Loyal, Regular, New/One-time and
At Risk so each group can receive a different campaign.

**Q5. What did you learn about discounts?**
Higher discount levels reduce profit margin. The `discount_impact.csv` output lets a manager
check whether extra orders from a promotion compensate for the margin lost.

**Q6. Which SQL concepts did you use?**
Aggregation with GROUP BY, COUNT DISTINCT, conditional filtering (loss-making orders),
a CTE with the LAG window function for month-over-month growth, and subqueries for revenue share.

**Q7. How did you clean the data?**
Removed duplicate order IDs, converted revenue/profit to numeric types, dropped rows with
missing dates or amounts, and derived month and margin fields for analysis.

**Q8. What would you improve next?**
Use real data, add demand forecasting and cohort retention, automate weekly refresh,
and deploy the dashboard in Streamlit or Power BI with filters.
