# AI Judgment – Zippto Night Owl

## 1. Where AI Helped

AI tools were used as an assistant during the development and analysis of the Zippto Night Owl project.

The main areas where AI helped were:

- Generating Python code for data cleaning and analysis.
- Supporting SQL and Pandas analytical workflows.
- Debugging errors in data processing.
- Helping structure contribution margin calculations.
- Supporting the development of the Streamlit dashboard.
- Suggesting ways to visualise business performance.
- Helping interpret experiment results.
- Improving the structure and clarity of business recommendations.

AI was used to accelerate development, not to replace analytical judgment.

## 2. How AI-Generated Results Were Verified

AI-generated code and interpretations were checked using independent validation steps.

### Data Validation

- Compared raw and cleaned record counts.
- Checked duplicate records.
- Verified test-order exclusions.
- Checked city standardisation.
- Verified UTC-to-IST conversion.
- Reconciled refund records against available orders.

### Financial Validation

The financial calculations were checked against the provided cost assumptions.

For example:

- Packaging cost: ₹7 per order.
- Rider costs varied by hour.
- Night store cost: ₹2,300 per store-night.
- Total night store operating cost: ₹20,60,800.

The contribution margin calculations were reconciled against the expected total operating costs.

### Experiment Validation

The experiment was evaluated using:
- Assignment group counts.
- Conversion rates.
- Ordering frequency.
- Statistical significance testing.
- Weekly treatment trends.
- Contribution margin comparison.

AI-generated interpretations were checked against the calculated statistics.

## 3. One Mistake Identified and Corrected

During the initial analysis, the night store operating cost was incorrectly allocated across day and night orders.

This caused an incorrect contribution margin calculation.

The issue was identified by reconciling the allocated store cost against the expected total:

896 store-nights × ₹2,300 = ₹20,60,800.

The allocation logic was corrected so that night store operating costs were allocated only to night orders.

The final calculation was rechecked to ensure that the total allocated cost matched ₹20,60,800.

This demonstrated why AI-generated code must be validated against business logic and source data.

## 4. What AI Could Not Decide

AI could help calculate and explain the results, but it could not independently determine whether Zippto should expand its night operations.

That decision required consideration of:

- Contribution margin.
- Operational costs.
- Customer behaviour.
- Experiment reliability.
- Business objectives.
- Long-term profitability.

The final recommendation was based on the verified analytical findings.

## 5. Key Learning

The most important learning from this project was that AI can accelerate analytics development, but data validation and business understanding remain essential.

A higher order count does not automatically mean higher profitability.

For this project, the most important business metric was contribution margin per order rather than order volume alone.