# Retail Customer Segmentation (RFM) and Revenue Analysis

Analysis of about 8,000 orders from 2,493 customers (synthetic practice data) using Python, SQL, Excel and Power BI.

## Business problem
Which customers bring the most money, which ones are leaving, and where should the marketing team spend?

## Dashboard
![Power BI dashboard](powerbi/dashboard.png)

## Key findings
- Revenue is Rs 11.3 crore. Electronics gives 61.7% of it.
- Top 20% of customers give 55.2% of revenue. 66.3% of customers buy more than once.
- RFM segments: Champions are 19% of customers but 34.6% of revenue.
- At Risk customers (frequent buyers who went quiet) are 21% of customers and 29.1% of revenue. Winning back 10% of them with a 10% discount gives about Rs 6.6 lakh net gain.
- Only about 40% of new customers return in month 1.

## Project structure
| Folder | Content |
| --- | --- |
| data | Raw sales, customers and products |
| python | Data generation, cleaning, RFM, campaign test |
| sql | Business queries (CTEs, window functions, cohort retention) |
| excel | Segment report and campaign simulator |
| powerbi | Dashboard and DAX measures |
| output | Clean data and results |

## How to run
```
pip install -r requirements.txt
python python/analysis.py
```

## Limitations
The data is synthetic, and the campaign test assumes each won back customer places one order of average size.
