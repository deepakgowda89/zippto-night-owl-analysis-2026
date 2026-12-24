# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

## 1. Project Overview

The objective of this project is to determine whether Zippto's late-night orders are financially sustainable.

The analysis covers:
- Data quality and cleaning.
- Contribution margin calculations.
- City-wise and time-wise performance.
- Customer ordering behaviour.
- Free-delivery experiment evaluation.
- Business recommendations.

**Analysis period:** 28 September 2026 – 22 November 2026.

**Night definition:** Orders placed between 00:00 and 03:59 IST.

Day orders refer to orders outside this time window.

## 2. M1 – Data Quality and Cleaning

The raw dataset contained 340,249 order records.

Several data quality checks were performed before analysis.

### Data quality issues identified

| Issue | Finding | Action |
|---|---|---|
| Duplicate delivered records | 1,053 exact duplicate delivered rows | Removed duplicate records |
| Test orders | 917 test orders across statuses | Excluded test orders |
| City inconsistencies | Multiple spellings and abbreviations | Standardised city names |
| UTC timestamps | 102,224 UTC timestamp records | Converted to IST |
| Duplicate refund records | 123 duplicate refund IDs | Removed duplicates |
| Refund mapping | 10,128 raw refund records | Matched refund IDs to original orders |
| Missing promo codes | 280,899 missing values | Treated as no promo where appropriate |

### City standardisation

The following mappings were applied:

- Bangalore, BLR and Bengaluru → Bengaluru.
- Bombay and Mumbai → Mumbai.
- Gurgaon and Gurugram → Gurugram.
- Hyd and Hyderabad → Hyderabad.

### Timestamp standardisation

UTC timestamps were converted to Indian Standard Time (IST) to ensure that orders were assigned to the correct hour and date.

### Refund reconciliation

- Raw refund records: 10,128.
- Unique refund IDs: 10,005.
- Matched refunds: 5,677.
- Unmatched refunds: 4,328.

Unmatched refunds were not automatically discarded or assigned to unrelated orders.

### Final cleaned dataset

The cleaned delivered dataset contained **319,394 records** after the documented cleaning steps.

Test orders and duplicate records were excluded from the analytical dataset.

## 3. M2 – Contribution Margin Analysis

### Methodology

Net revenue was calculated using:

Net Revenue = 22% × (GMV - Discount) + Delivery Fee

Variable contribution margin:

Variable CM = Net Revenue - Rider Cost - Packaging Cost + Refund Impact

Final contribution margin:

Final CM = Variable CM - Allocated Store Operating Cost

Packaging cost was ₹7 per order.

Rider costs varied by time:

| Hour Band | Rider Cost per Order |
|---|---:|
| 00:00–03:59 | ₹58 |
| 04:00–05:59 | ₹42 |
| 06:00–21:59 | ₹34 |
| 22:00–23:59 | ₹42 |

Night store operating cost was ₹2,300 per store-night.

There were 16 stores operating across 56 nights, resulting in 896 store-nights.

Total night store operating cost:

896 × ₹2,300 = ₹20,60,800

### Day versus Night Performance

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Net Revenue | ₹20,067,264.76 | ₹3,336,581.57 |
| Rider Cost | ₹5,026,270 | ₹1,701,894 |
| Packaging Cost | ₹1,010,681 | ₹205,401 |
| Refund Impact | -₹330,832.20 | -₹83,379.62 |
| Store Cost | ₹0 | ₹20,60,800 |
| Final Contribution Margin | ₹13,699,481.55 | -₹714,893.05 |
| CM per Order | ₹94.88 | -₹24.36 |

### Interpretation

Day operations generate positive contribution margin.

Night operations generate negative contribution margin because of higher delivery costs and fixed store operating expenses.

Night operations therefore require changes in pricing, delivery efficiency and store utilisation.

## 4. M3 – Business Questions and Findings

### Q1. How many delivered orders remain after cleaning?

319,394 delivered records remained after the documented cleaning process.

### Q2. Which cities generate the highest net revenue?

| City | Net Revenue |
|---|---:|
| Bengaluru | ₹32,361,152.59 |
| Mumbai | ₹29,365,038.24 |
| Gurugram | ₹17,151,299.54 |
| Hyderabad | ₹16,943,510.92 |

Bengaluru generated the highest net revenue.

### Q3. What percentage of orders are night orders?

Night orders represented approximately 16.89% of the 173,726 records in the dashboard dataset.

### Q4. How does average order value differ between day and night?

| Order Type | Average Order Value |
|---|---:|
| Day | ₹575.36 |
| Night | ₹475.10 |

Night orders have a lower average order value.

*These AOV figures are from the initial order-level analysis and should be interpreted with the corresponding dataset version.*

### Q5. Are night orders delivered on time?

| Order Type | On-time Delivery |
|---|---:|
| Day | 66.57% |
| Night | 80.30% |

Night orders showed a higher on-time delivery percentage in the initial analysis.

### Q6. Which period is more profitable?

Day operations are more profitable.

- Day CM/order: ₹94.88.
- Night CM/order: -₹24.36.

### Q7. Which cities require attention?

City-wise contribution margin analysis should be used to identify locations with the weakest night profitability.

Management should prioritise locations with negative contribution margin per order and low order density.

### Q8. Do night customers repeat their orders?

The initial customer analysis identified:

- Night customers: 8,968.
- Repeat customers: 7,695.
- Repeat rate: 85.81%.

This suggests substantial repeat activity among night customers.

### Q9. How does the refund rate differ?

Initial analysis:

- Day refund rate: 1.84%.
- Night refund rate: 2.76%.

Night orders showed a higher refund rate.

### Q10. How many duplicate records were identified?

The delivered dataset contained 1,053 exact duplicate rows, which were removed during cleaning.

Duplicate refund IDs were also checked separately.

### Q11. How many records required UTC conversion?

102,224 timestamp records were identified as UTC records and converted to IST.

### Q12. Did free delivery improve night ordering behaviour?

The experiment showed:

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned Customers | 20,902 | 21,098 |
| Night Buyers | 4,426 | 4,542 |
| Night Orders | 13,589 | 15,754 |
| Conversion Rate | 21.175% | 21.528% |
| Orders per Assigned Customer | 0.6501 | 0.7467 |
| Orders per Buyer | 3.0703 | 3.4685 |

Conversion lift was approximately 0.35 percentage points.

The statistical test returned:

- Z-statistic: 0.8829.
- P-value: 0.3773.
- 95% confidence interval: approximately -0.43 to +1.14 percentage points.

The conversion improvement was not statistically significant.

The experiment also showed lower variable contribution margin per order for the free-delivery group.

Therefore, free delivery should not be considered a proven profitable strategy.

## 5. M4 – Experiment Analysis

### Experiment Design

The experiment compared:
- Control group.
- Free-delivery treatment group.

Assignment counts were reasonably balanced.

No duplicate customer assignments were identified.

### Conversion Analysis

The treatment conversion rate was slightly higher than control.

However, the difference was not statistically significant.

### Ordering Frequency

The Mann-Whitney test returned a p-value of approximately 0.016.

This indicates a difference in the distributions of ordering frequency between groups. It does not, by itself, prove that the treatment increased average ordering frequency.

### Weekly Trend

The treatment group's ordering-frequency lift declined over time:

| Week | Relative Lift |
|---|---:|
| Week 1 | +36.5% |
| Week 2 | +27.1% |
| Week 3 | +12.1% |
| Week 4 | +14.4% |
| Week 5 | +10.2% |
| Week 6 | +12.5% |
| Week 7 | +7.5% |
| Week 8 | -0.1% |

This pattern is consistent with a possible novelty effect.

### Experiment Economics

| Metric | Control | Free Delivery |
|---|---:|---:|
| Orders | 13,589 | 15,754 |
| AOV | ₹474.54 | ₹475.54 |
| Variable CM | ₹842,317.99 | ₹586,968.58 |
| Variable CM per Order | ₹61.99 | ₹37.26 |
| Allocated Store Cost | ₹954,374.51 | ₹1,106,425.49 |
| Final CM | -₹150,856.22 | -₹564,036.83 |
| Final CM per Order | -₹11.10 | -₹35.80 |

Store costs were allocated based on order share. These are accounting allocations, not independently measured experiment-specific store costs.

### Experiment Conclusion

Free delivery increased observed order volume but did not produce a statistically significant conversion improvement.

It also reduced contribution margin per order.

The recommendation is to avoid blanket free delivery and test more targeted promotions.

## 6. M5 – Interactive Dashboard

A Streamlit dashboard was developed to explore the business performance.

### Dashboard Features

- City filter.
- Hour-band filter.
- Week filter.
- Experiment-group filter.
- Total orders and GMV.
- Average order value.
- Net revenue.
- Contribution margin.
- Contribution margin per order.
- Refund and delivery performance.
- City-wise profitability.
- Hour-band performance.
- Weekly trends.
- Experiment comparison.
- Order-level drill-down.

The dashboard allows users to change filters and dynamically explore the results.

## 7. M6 – CFO Recommendation

The analysis indicates that the current night operating model is not financially sustainable.

The main recommendations are:

1. Avoid blanket free-delivery campaigns.
2. Improve rider cost efficiency.
3. Review night store utilisation.
4. Identify cities with weak night contribution margins.
5. Test targeted pricing and promotions.
6. Monitor contribution margin per order rather than order growth alone.

Zippto should improve night unit economics before expanding late-night operations.

## 8. M7 – AI Judgment

AI tools were used to support coding, debugging, analytical workflows and interpretation.

The analytical results were checked against source data, record counts, cost assumptions and reconciliation calculations.

An initial mistake involved allocating night store operating costs incorrectly to day orders. This