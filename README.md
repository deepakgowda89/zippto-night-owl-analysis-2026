# 🌙 Zippto Night Owl – Late-Night Order Profitability Analysis

An end-to-end Data Analytics project investigating whether late-night food delivery orders are profitable and whether free delivery improves business performance.

## 🎯 Project Overview

Zippto wants to understand whether its late-night delivery operations generate sustainable profits.

This project analyses order-level data, revenue, contribution margins, refunds, operating costs, city performance, and a free-delivery experiment to identify profitability challenges and recommend business improvements.

## 📊 Key Business Findings

**Analysis Period:** 28 September – 22 November 2026

| Metric | Result |
|---|---:|
| Total Orders | 173,726 |
| Night Orders | 29,343 |
| Night GMV | ₹1,39,40,154.26 |
| Night Revenue | ₹33,36,581.57 |
| Night Contribution Margin | -₹7,14,893.05 |
| Night CM per Order | -₹24.36 |

### City-wise Night Profitability

| City | CM per Order |
|---|---:|
| Hyderabad | -₹54.67 |
| Gurugram | -₹53.49 |
| Mumbai | -₹12.34 |
| Bengaluru | -₹4.69 |

**Key Insight:** Late-night operations are currently loss-making. Bengaluru is closest to break-even, while Hyderabad and Gurugram have the weakest profitability.

## 🧪 Free Delivery Experiment

The project evaluates whether offering free delivery improves night-time order frequency.

Key findings:
- 42,000 customers were assigned to control and treatment groups.
- Cumulative order-frequency lift: **14.85%**.
- First-seven-day order-frequency lift: **36.57%**.
- Weekly lift weakened toward zero in the final observed week.

**Business Insight:** Free delivery increased order frequency, but increased demand does not automatically translate into higher contribution margin.

## 💡 Business Recommendations

1. Avoid expanding blanket free delivery without profitability validation.
2. Investigate high-loss cities, particularly Hyderabad and Gurugram.
3. Experiment with minimum order values and targeted promotional offers.
4. Optimise night-time staffing and store availability.
5. Evaluate future experiments using incremental contribution margin per assigned customer.

## 📈 Interactive Dashboard

The Streamlit dashboard provides:

- Business KPI overview.
- Dynamic city, hour-band, week, and experiment-group filters.
- Day and night performance analysis.
- City-wise night profitability.
- Weekly contribution margin trends.
- Free-delivery experiment comparison.
- Order-level data exploration.

## 🛠️ Technology Stack

- Python
- Pandas
- NumPy
- Streamlit
- Plotly
- SciPy
- Statistical Analysis
- Business Analytics
- Data Visualization
- Experiment Analysis

## 📁 Project Structure

```text
zippto-night-owl-analysis-2026/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│   ├── raw/
│   └── processed/
│       └── dashboard_orders.csv
│
├── notebooks/
│   └── analysis.ipynb
│
└── reports/
    ├── cfo_memo.md
    ├── final_analysis.md
    └── experiment analysis reports
```

## 🚀 Run Locally

Clone the repository:

```bash
git clone https://github.com/deepakgowda89/zippto-night-owl-analysis-2026.git
```

Navigate into the project:

```bash
cd zippto-night-owl-analysis-2026
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard:

```bash
streamlit run app.py
```

## ☁️ Deployment

The dashboard is built using Streamlit and can be deployed through Streamlit Community Cloud by connecting the GitHub repository and selecting `app.py` as the application entry point.

## 📌 Analytical Notes

- The dashboard uses a processed order-level dataset.
- Customer-level identifiers are excluded from the public dashboard.
- Customer conversion and repeat-purchase metrics require assigned-customer-level data.
- Experiment results use assigned-customer denominators in the supporting analysis.
- Financial conclusions are based on the project's documented revenue, refund, variable-cost, and operating-cost methodology.

## 👨‍💻 Author

**Deepak Y C**

BE – Information Science and Engineering

GitHub: [deepakgowda89](https://github.com/deepakgowda89)