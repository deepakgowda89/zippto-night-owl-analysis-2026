# Zippto Night Owl – Business Questions and Queries

## Analysis Methodology

The analysis uses cleaned delivered orders, standardised city names, IST timestamps, unique order IDs and matched refund records.

Definitions:
- Night: 00:00–03:59 IST.
- Day: All other hours.
- Launch date: 28 September 2026.
- Net revenue = 22% × (GMV - Discount) + Delivery Fee.
- Contribution margin = Net Revenue - Rider Cost - Packaging Cost - Refund Impact - Allocated Night Store Cost.

The SQL examples below use standardised analytical tables named `clean_delivered` and `clean_refunds`, created by the data-cleaning workflow.

## Q1. How many delivered orders remain after cleaning?
Query:

```sql
SELECT COUNT(*) AS cleaned_delivered_orders
FROM clean_delivered;
```

Answer: 316,981 unique delivered orders.

**Interpretation:** Duplicate records, test orders and repeated order IDs were removed before the final analysis.

## Q2. What is net GMV by city since launch?

**Query:**

```sql
SELECT
    d.city,
    SUM(d.gmv) + COALESCE(SUM(r.refund_gmv), 0) AS net_gmv
FROM clean_delivered d
LEFT JOIN clean_refunds r
    ON d.order_id = r.original_order_id
WHERE d.created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY d.city
ORDER BY net_gmv DESC;
```

**Answer:**

| City | Net GMV |
|---|---:|
| Bengaluru | ₹32,119,888.75 |
| Mumbai | ₹29,161,024.59 |
| Gurugram | ₹17,013,914.02 |
| Hyderabad | ₹16,812,980.89 |

**Interpretation:** Bengaluru generates the highest net GMV.

## Q3. What percentage of orders are night orders?

**Query:**

```sql
SELECT
    ROUND(
        100.0 * SUM(CASE WHEN EXTRACT(HOUR FROM created_at_ist) < 4
                         THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS night_order_share
FROM clean_delivered
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';
```

**Answer:** 16.89%.

**Interpretation:** Approximately one in six delivered orders occurs during night hours.

## Q4. What is the average order value for day and night?

**Query:**

```sql
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS order_period,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM clean_delivered
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY order_period;
```

**Answer:**

- Day: ₹575.30
- Night: ₹475.08

**Interpretation:** Night orders have a lower average order value.

## Q5. What is the on-time delivery percentage?

**Query:**

```sql
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS order_period,
    ROUND(
        100.0 * AVG(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1.0 ELSE 0.0
            END
        ),
        2
    ) AS on_time_percentage
FROM clean_delivered
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY order_period;
```

**Answer:**

- Day: 66.58%.
- Night: 80.31%.

**Interpretation:** Night orders show better on-time delivery performance in this dataset.

## Q6. What is contribution margin per order?

**Query:**

```sql
SELECT
    order_period,
    SUM(final_cm) AS total_contribution_margin,
    AVG(final_cm) AS contribution_margin_per_order
FROM analytical_orders
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY order_period;
```

Here, `analytical_orders` contains the calculated final contribution margin, including refund impact and allocated night store costs.

**Answer:**

| Period | Total CM | CM/order |
|---|---:|---:|
| Day | ₹13,699,481.55 | ₹94.88 |
| Night | -₹714,893.05 | -₹24.36 |

Night store operating costs total ₹20,60,800 across 896 store-nights.

**Interpretation:** Night operations are currently loss-making.

## Q7. Which city has the most negative night contribution margin per order?

**Query:**

```sql
SELECT
    city,
    AVG(final_cm) AS night_cm_per_order
FROM analytical_orders
WHERE order_period = 'Night'
GROUP BY city
ORDER BY night_cm_per_order ASC;
```

**Answer:**

| City | CM/order |
|---|---:|
| Hyderabad | -₹54.67 |
| Gurugram | -₹53.49 |
| Mumbai | -₹12.34 |
| Bengaluru | -₹4.69 |

**Interpretation:** Hyderabad needs the highest priority for night-operation cost improvements.

## Q8. What is the night customer repeat rate?

**Query:**

```sql
WITH customer_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM clean_delivered
    WHERE EXTRACT(HOUR FROM created_at_ist) < 4
      AND created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        AS repeat_customers,
    ROUND(
        100.0 * SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END)
        / COUNT(*),
        2
    ) AS repeat_rate
FROM customer_orders;
```

**Answer:**

- Night customers: 8,968.
- Repeat customers: 7,687.
- Repeat rate: 85.72%.

**Interpretation:** Night customers demonstrate substantial repeat ordering behaviour.

## Q9. What is the refund rate for day and night orders?

**Query:**

```sql
SELECT
    order_period,
    ROUND(
        100.0 * SUM(refunded_gmv)
        / SUM(gmv),
        2
    ) AS refund_rate
FROM analytical_orders
GROUP BY order_period;
```

Answer:

- Day: 1.83%.
- Night: 2.72%.

Interpretation: Night orders have a higher refunded GMV percentage.

## Q10. How many duplicate order rows were removed?

Query:

```sql
SELECT COUNT(*) AS duplicate_rows
FROM (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY created_at
        ) AS row_num
    FROM raw_orders
) t
WHERE row_num > 1;
```

Cleaning findings:

- Exact duplicate delivered rows: 1,053.
- Additional repeated delivered order IDs removed: 2,413.
- Delivered test orders: 886, including 5 overlapping exact duplicates.
- Final cleaned unique delivered orders: 316,981.

There were 1,133 exact duplicate rows across all raw order statuses.

## Q11. How many raw records contain UTC timestamps?

Query:

```sql
SELECT COUNT(*) AS utc_timestamp_rows
FROM raw_orders
WHERE created_at LIKE '%Z';
```

Answer:102,224 raw records.

Interpretation: These records were converted to IST before assigning orders to time periods.

## Q12. How did free delivery affect night orders per assigned customer?

Query:

```sql
WITH night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS order_count
    FROM clean_delivered
    WHERE EXTRACT(HOUR FROM created_at_ist) < 4
      AND created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
    GROUP BY customer_id
),
experiment AS (
    SELECT
        a.experiment_group,
        COUNT(DISTINCT a.customer_id) AS assigned_customers,
        SUM(COALESCE(n.order_count, 0)) AS night_orders
    FROM experiment_assignment a
    LEFT JOIN night_orders n
        ON a.customer_id = n.customer_id
    GROUP BY a.experiment_group
)
SELECT
    experiment_group,
    assigned_customers,
    night_orders,
    night_orders * 1.0 / assigned_customers
        AS orders_per_assigned_customer
FROM experiment;
```

Answer:

| Group | Assigned customers | Night orders | Orders per assigned customer |
|---|---:|---:|---:|
| Control | 20,902 | 13,589 | 0.6501 |
| Free Delivery | 21,098 | 15,754 | 0.7467 |

Percentage lift:

```text
((0.7467 / 0.6501) - 1) × 100
= 14.85%
```

Interpretation: The free-delivery group generated approximately 14.85% more night orders per assigned customer.

However, this does not establish that free delivery is profitable. The experiment's conversion improvement was not statistically significant, and the treatment group had lower contribution margin per order.

## Final Conclusion

The analysis shows that night operations have a negative contribution margin despite strong repeat customer behaviour and better on-time delivery.

The business should focus on improving night unit economics, reducing delivery costs, and testing targeted promotions rather than offering blanket free delivery.