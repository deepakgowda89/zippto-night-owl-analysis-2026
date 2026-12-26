# Zippto Night Owl: Are Late-Night Orders Making or Losing Money?

## 1. Project Overview

The objective of this project is to determine whether Zippto's late-night operations are financially sustainable.

The analysis evaluates:
- Data quality and cleaning.
- Contribution margin and unit economics.
- City-wise and time-wise performance.
- Customer ordering behaviour.
- Free-delivery experiment performance.
- Business recommendations.

**Analysis period:** 28 September 2026 – 22 November 2026.

**Night definition:** Orders placed between 00:00 and 03:59 IST.

Day orders refer to orders outside this time window.

### Dataset overview

| Dataset | Records |
|---|---:|
| Raw orders | 340,249 |
| Cleaned delivered orders | 319,394 |
| Post-launch delivered orders | 175,041 |
| Final dashboard orders | 173,726 |

The dashboard dataset contains 144,383 day orders and 29,343 night orders.

## 2. M1 – Data Quality and Cleaning

The raw dataset contained 340,249 order records.

The following data quality checks were performed:

| Issue | Finding | Action |
|---|---|---|
| Exact duplicate delivered rows | 1,053 | Removed |
| Test orders | 917 across statuses | Excluded |
| City inconsistencies | Multiple spellings and abbreviations | Standardised |
| UTC timestamps | 102,224 | Converted to IST |
| Duplicate refund IDs | 123 | Removed |
| Raw refund records | 10,128 | Reconciled |
| Missing promo codes | 280,899 | Treated as no promo where appropriate |

### City standardisation

- Bangalore, BLR and Bengaluru → Bengaluru.
- Bombay and Mumbai → Mumbai.
- Gurgaon and Gurugram → Gurugram.
- Hyd and Hyderabad → Hyderabad.

### Timestamp standardisation

UTC timestamps were converted to Indian Standard Time to ensure accurate assignment of orders to dates and hour bands.

### Refund reconciliation

| Metric | Records |
|---|---:|
| Raw refund records | 10,128 |
| Unique refund IDs | 10,005 |
| Matched refunds | 5,677 |
| Unmatched refunds | 4,328 |

Unmatched refunds were not automatically assigned to unrelated orders.

### Final dataset

The full cleaned delivered dataset contains 319,394 records.

The post-launch dataset contains 175,041 records, while the final dashboard contains 173,726 records.

These counts represent different stages of the analytical workflow and should not be treated as interchangeable.

## 3. M2 – Contribution Margin Analysis

### Methodology

Net Revenue:

Net Revenue = 22% × (GMV - Discount) + Delivery Fee

Variable Contribution Margin:

Variable CM = Net Revenue - Rider Cost - Packaging Cost + Refund Impact

Refund impact is represented as a negative value.

Final Contribution Margin:

Final CM = Variable CM - Allocated Store Operating Cost

Packaging cost is ₹7 per order.

### Rider cost by hour

| Hour Band | Rider Cost |
|---|---:|
| 00:00–03:59 | ₹58 |
| 04:00–05:59 | ₹42 |
| 06:00–21:59 | ₹34 |
| 22:00–23:59 | ₹42 |

Night store operating cost is ₹2,300 per store-night.

There are 16 stores operating across 56 nights.

Total store-nights = 16 × 56 = 896.

Total allocated night store cost:

896 × ₹2,300 = ₹20,60,800.

### Day versus Night Performance

| Metric | Day | Night |
|---|---:|---:|
| Orders | 144,383 | 29,343 |
| Net Revenue | ₹20,067,264.76 | ₹3,336,581.57 |
| Rider Cost | ₹5,026,270 | ₹1,701,894 |
| Packaging Cost | ₹1,010,681 | ₹205,401 |
| Refund Impact | -₹330,832.21 | -₹83,379.62 |
| Store Cost | ₹0 | ₹20,60,800 |
| Final CM | ₹13,699,481.55 | -₹714,893.05 |
| CM per Order | ₹94.88 | -₹24.36 |

### Interpretation

Day operations generate positive contribution margin.

Night operations generate negative contribution margin, with an average loss of ₹24.36 per order.

The combination of higher rider costs and fixed night store operating expenses makes the current night operating model financially challenging.

## 4. M3 – Business Questions and Findings

### Q1. How many delivered orders remain after cleaning?

The full cleaned delivered dataset contains 319,394 records.

The final dashboard uses 173,726 post-launch records.

### Q2. Which cities generate the highest GMV?

| City | GMV |
|---|---:|
| Bengaluru | ₹32,768,928.70 |
| Mumbai | ₹29,750,190.00 |
| Gurugram | ₹17,351,666.92 |
| Hyderabad | ₹17,133,019.82 |

Bengaluru generates the highest GMV.

### Q3. What percentage of orders are night orders?

Night orders: 29,343.

Total dashboard orders: 173,726.

Night order share = 16.89%.

Approximately one in six delivered orders occurs during night hours.

### Q4. How does average order value differ between day and night?

| Order Type | AOV |
|---|---:|
| Day | ₹575.30 |
| Night | ₹475.08 |

Night orders have a lower average order value.

### Q5. Are night orders delivered on time?

| Order Type | On-time Delivery |
|---|---:|
| Day | 66.58% |
| Night | 80.31% |

Night orders have a higher on-time delivery percentage in the analysed dataset.

### Q6. Which period is more profitable?

| Order Type | CM per Order |
|---|---:|
| Day | ₹94.88 |
| Night | -₹24.36 |

Day operations are significantly more profitable.

### Q7. Which cities have the weakest night profitability?

| City | Night CM per Order |
|---|---:|
| Hyderabad | -₹54.67 |
| Gurugram | -₹53.49 |
| Mumbai | -₹12.34 |
| Bengaluru | -₹4.69 |

Hyderabad and Gurugram have the weakest night contribution margins.

These cities should be prioritised for operational cost improvements.

### Q8. Do night customers repeat their orders?

| Metric | Value |
|---|---:|
| Night customers | 8,968 |
| Repeat customers | 7,687 |
| Repeat rate | 85.72% |

The high repeat rate indicates substantial recurring night customer activity.

### Q9. How does the refund impact differ between day and night?

| Order Type | Refund Impact |
|---|---:|
| Day | -₹330,832.21 |
| Night | -₹83,379.62 |

Refund impact is negative for both periods.

The refund rate should be interpreted separately from refund impact because they measure different things.

### Q10. How many duplicate records were identified?

- Exact duplicate delivered rows: 1,053.
- Duplicate refund IDs: 123.
- Test orders across all statuses: 917.

Duplicate records were removed during the cleaning workflow.

### Q11. How many records required UTC conversion?

102,224 raw timestamp records were identified as UTC timestamps and converted to IST.

This ensures accurate time-based profitability analysis.

### Q12. Did free delivery improve night ordering behaviour?

| Metric | Control | Free Delivery |
|---|---:|---:|
| Assigned customers | 20,902 | 21,098 |
| Night buyers | 4,426 | 4,542 |
| Night orders | 13,589 | 15,754 |
| Conversion rate | 21.175% | 21.528% |
| Orders per assigned customer | 0.6501 | 0.7467 |
| Orders per buyer | 3.0703 | 3.4685 |

Free delivery increased observed night orders per assigned customer.

However, the conversion improvement was approximately 0.35 percentage points and was not statistically significant.

The experiment therefore does not establish that free delivery creates a reliable conversion improvement.

## 5. M4 – Experiment Analysis

### Experiment design

The experiment compared:
- Control group.
- Free-delivery treatment group.

Assignment counts were reasonably balanced, with no duplicate customer assignments identified.

### Conversion analysis

| Metric | Result |
|---|---:|
| Control conversion | 21.175% |
| Treatment conversion | 21.528% |
| Absolute lift | +0.35 percentage points |
| Z-statistic | 0.8829 |
| P-value | 0.3773 |
| 95% confidence interval | Approximately -0.43 to +1.14 percentage points |

The conversion difference was not statistically significant.

### Ordering frequency

The Mann-Whitney test returned a p-value of approximately 0.016.

This indicates a difference in the distributions of ordering frequency between groups. It does not independently establish a difference in average ordering frequency.

### Weekly trend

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

The declining lift is consistent with a possible novelty effect.

### Experiment economics

The dashboard's current experiment-group calculations include both day and night orders. The following economics are specifically for night orders:

| Metric | Control | Free Delivery |
|---|---:|---:|
| Orders | 13,589 | 15,754 |
| GMV | ₹64,48,561.05 | ₹74,91,593.21 |
| Net Revenue | ₹17,25,603 | ₹16,10,979 |
| Variable CM | ₹8,42,317.99 | ₹5,86,968.58 |
| Final CM | -₹1,51,791.18 | -₹5,63,101.87 |
| Final CM per Order | -₹11.17 | -₹35.74 |

The free-delivery group generated more night orders but had substantially lower contribution margin per order.

Store costs must be interpreted according to the allocation method used in the analytical workflow.

### Experiment conclusion

Free delivery increased observed order volume but did not produce a statistically significant conversion improvement.

It also reduced night contribution margin per order.

The recommendation is to avoid blanket free delivery and test targeted promotions with profitability safeguards.

## 6. M5 – Interactive Dashboard

An interactive Streamlit dashboard was developed to explore business performance.

### Dashboard features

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

**Live Dashboard:** https://zippto-night-owl-analysis-2026.streamlit.app/

**GitHub Repository:** https://github.com/deepakgowda89/zippto-night-owl-analysis-2026

## 7. M6 – CFO Recommendation

The analysis indicates that the current night operating model is not financially sustainable.

### Key recommendations

1. Avoid blanket free-delivery campaigns.
2. Improve rider cost efficiency during night hours.
3. Review night store utilisation and fixed operating expenses.
4. Prioritise Hyderabad and Gurugram for night profitability improvements.
5. Test targeted promotions instead of offering discounts to all customers.
6. Monitor contribution margin per order rather than order growth alone.
7. Track refund rates and delivery costs regularly.

### Final recommendation

Zippto should improve night unit economics before expanding late-night operations.

The business should prioritise profitable customer growth rather than increasing order volume without considering operating costs.

## 8. M7 – AI Judgment

AI tools were used to support coding, debugging, analytical workflows and interpretation.

AI assistance was useful for:
- Structuring the analytical workflow.
- Writing and debugging Python code.
- Developing dashboard components.
- Explaining statistical test results.
- Structuring business recommendations.

### How results were validated

The results were checked against:
- Original source data.
- Raw and cleaned record counts.
- Refund reconciliation.
- Store operating cost calculations.
- Contribution margin formulas.
- Experiment group metrics.

### Mistake identified

An initial mistake involved allocating night store operating costs incorrectly to day orders.

This was identified by reconciling the total allocated store cost against the expected cost of ₹20,60,800.

The allocation logic was corrected so that night store costs were assigned to night operations.

AI-generated code and interpretations were treated as suggestions and were checked against the actual dataset.

## 9. Overall Conclusion

The analysis reveals that night operations have strong customer repeat behaviour and better on-time delivery performance than day operations.

However, night operations generate negative contribution margin.

The free-delivery experiment increased observed night ordering frequency, but the conversion improvement was not statistically significant and contribution margin per order declined.

The business should focus on:
- Improving night unit economics.
- Reducing rider and store operating costs.
- Prioritising weaker-performing cities.
- Testing targeted promotions.
- Monitoring contribution margin alongside customer growth.

**Final business conclusion: Night demand exists, but Zippto must improve profitability before scaling its late-night operations.**