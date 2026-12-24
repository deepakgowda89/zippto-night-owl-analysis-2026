import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl | Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM CSS - PREMIUM DARK GRADIENT THEME
# =========================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #080d20 0%,
        #151936 45%,
        #21183d 100%
    );
    color: #f1f5f9;
}

/* Remove default top padding */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Main headings */
h1, h2, h3 {
    color: #f8fafc !important;
    font-weight: 750 !important;
}

/* Paragraph text */
p, label {
    color: #cbd5e1 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #11182e,
        #21183d
    );
    border-right: 1px solid #343b64;
}

/* KPI cards */
div[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        rgba(64, 57, 119, 0.85),
        rgba(45, 35, 91, 0.95)
    );
    border: 1px solid rgba(139, 130, 255, 0.35);
    padding: 22px 20px;
    border-radius: 18px;
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.25);
    transition: 0.3s ease;
}

div[data-testid="stMetric"]:hover {
    border: 1px solid #a78bfa;
    transform: translateY(-3px);
}

div[data-testid="stMetricLabel"] {
    color: #c4b5fd !important;
    font-size: 14px !important;
}

div[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 27px !important;
    font-weight: 800 !important;
}

/* Select boxes */
div[data-baseweb="select"] > div {
    background-color: #202746;
    border-color: #555b91;
    border-radius: 10px;
}

/* Dataframes */
div[data-testid="stDataFrame"] {
    border: 1px solid #41466f;
    border-radius: 12px;
}

/* Buttons */
.stDownloadButton button {
    background: linear-gradient(90deg, #7c3aed, #4f46e5);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 20px;
}

/* Dividers */
hr {
    border-color: #424766;
}

/* Custom information cards */
.info-card {
    background: linear-gradient(
        120deg,
        rgba(79, 70, 229, 0.20),
        rgba(124, 58, 237, 0.15)
    );
    border: 1px solid #55518c;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    possible_paths = [
        Path(__file__).parent / "data" / "processed" / "dashboard_orders.csv",
        Path(__file__).parent.parent / "data" / "processed" / "dashboard_orders.csv",
        Path("../data/processed/dashboard_orders.csv")
    ]

    file_path = next(
        (p for p in possible_paths if p.exists()),
        None
    )

    if file_path is None:
        raise FileNotFoundError(
            "dashboard_orders.csv not found. "
            "Check your data/processed folder."
        )

    df = pd.read_csv(file_path)

    # Convert date columns
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="coerce"
    )

    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"],
        errors="coerce"
    )

    # Numeric columns
    numeric_columns = [
        "gmv",
        "discount",
        "delivery_fee",
        "net_revenue",
        "variable_cm",
        "refund_impact",
        "store_cost_per_order",
        "final_cm",
        "promised_minutes",
        "delivered_minutes"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

    return df


try:
    df = load_data()

except Exception as e:
    st.error(f"Unable to load dashboard data: {e}")
    st.stop()


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<h1 style='font-size:42px; margin-bottom:0;'>
🌙 ZIPPT0 NIGHT OWL
</h1>

<h3 style='color:#c4b5fd !important; margin-top:5px;'>
Late-Night Order Profitability Intelligence
</h3>

<p style='font-size:16px;'>
An interactive business intelligence dashboard to understand
night-time profitability, customer behaviour and experiment performance.
</p>
""", unsafe_allow_html=True)

st.divider()


# =========================================================
# SIDEBAR FILTERS
# =========================================================

st.sidebar.markdown("# 🌙 Night Owl")
st.sidebar.caption("Business Intelligence Dashboard")
st.sidebar.divider()

st.sidebar.subheader("🎛️ Dashboard Filters")

# City filter
cities = sorted(df["city"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

# Hour band filter
hour_bands = sorted(df["hour_band"].dropna().unique())

selected_hour_bands = st.sidebar.multiselect(
    "Select Hour Band",
    hour_bands,
    default=hour_bands
)

# Week filter
weeks = sorted(df["week"].dropna().unique())

selected_weeks = st.sidebar.multiselect(
    "Select Week",
    weeks,
    default=weeks
)

# Experiment filter
groups = sorted(df["experiment_group"].dropna().unique())

selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    groups,
    default=groups
)

st.sidebar.divider()

st.sidebar.markdown("""
**Time Period**

🌙 Night: 00:00–03:59

☀️ Day: 06:00–21:59

🌆 Late Night: 22:00–23:59
""")

st.sidebar.caption("Zippto Analytics | 2026")


# =========================================================
# APPLY FILTERS
# =========================================================

filtered = df[
    (df["city"].isin(selected_cities)) &
    (df["hour_band"].isin(selected_hour_bands)) &
    (df["week"].isin(selected_weeks)) &
    (df["experiment_group"].isin(selected_groups))
].copy()


if filtered.empty:
    st.warning("No records found for the selected filters.")
    st.stop()


# =========================================================
# BUSINESS PERFORMANCE KPI
# =========================================================

st.markdown("## 📊 Business Performance")

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

total_net_revenue = filtered["net_revenue"].sum()

total_cm = filtered["final_cm"].sum()

avg_order_value = (
    total_gmv / total_orders
    if total_orders > 0 else 0
)

cm_per_order = (
    total_cm / total_orders
    if total_orders > 0 else 0
)

# Night repeat rate
night_data = filtered[
    filtered["order_type"] == "Night"
]

night_customer_orders = night_data.groupby(
    "customer_id"
).size()

if len(night_customer_orders) > 0:
    repeat_rate = (
        (night_customer_orders >= 2).sum()
        / len(night_customer_orders)
    ) * 100
else:
    repeat_rate = 0

# On-time delivery
if (
    "delivered_minutes" in filtered.columns
    and "promised_minutes" in filtered.columns
):
    valid_delivery = filtered.dropna(
        subset=["delivered_minutes", "promised_minutes"]
    )

    if len(valid_delivery) > 0:
        on_time_rate = (
            (
                valid_delivery["delivered_minutes"]
                <= valid_delivery["promised_minutes"]
            ).mean()
        ) * 100
    else:
        on_time_rate = 0
else:
    on_time_rate = 0


# First KPI row
c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Orders",
    f"{total_orders:,}"
)

c2.metric(
    "Total GMV",
    f"₹{total_gmv:,.0f}"
)

c3.metric(
    "Average Order Value",
    f"₹{avg_order_value:,.2f}"
)

c4.metric(
    "Net Revenue",
    f"₹{total_net_revenue:,.0f}"
)


# Second KPI row
c5, c6, c7, c8 = st.columns(4)

c5.metric(
    "Contribution Margin",
    f"₹{total_cm:,.0f}"
)

c6.metric(
    "CM per Order",
    f"₹{cm_per_order:,.2f}"
)

c7.metric(
    "Night Repeat Rate",
    f"{repeat_rate:.2f}%"
)

c8.metric(
    "On-Time Delivery",
    f"{on_time_rate:.2f}%"
)

st.divider()


# =========================================================
# CITY-WISE PROFITABILITY
# =========================================================

st.markdown("## 🏙️ City-wise Business Performance")

city_summary = (
    filtered.groupby("city")
    .agg(
        orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        total_cm=("final_cm", "sum")
    )
    .reset_index()
)

city_summary["cm_per_order"] = (
    city_summary["total_cm"] /
    city_summary["orders"]
)

col1, col2 = st.columns(2)

with col1:

    fig_city = px.bar(
        city_summary.sort_values("total_cm", ascending=False),
        x="city",
        y="total_cm",
        color="city",
        text_auto=".3s",
        title="Total Contribution Margin by City",
        template="plotly_dark"
    )

    fig_city.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        height=420,
        xaxis_title="City",
        yaxis_title="Contribution Margin (₹)"
    )

    st.plotly_chart(
        fig_city,
        use_container_width=True
    )


with col2:

    fig_city_cm = px.bar(
        city_summary.sort_values("cm_per_order"),
        x="city",
        y="cm_per_order",
        color="cm_per_order",
        color_continuous_scale="RdYlGn",
        text_auto=".2f",
        title="CM per Order by City",
        template="plotly_dark"
    )

    fig_city_cm.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=420,
        xaxis_title="City",
        yaxis_title="CM per Order (₹)"
    )

    st.plotly_chart(
        fig_city_cm,
        use_container_width=True
    )


st.markdown("### City Performance Details")

st.dataframe(
    city_summary.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =========================================================
# NIGHT PROFITABILITY
# =========================================================

st.markdown("## 🌃 Night-time Profitability")

night_summary = (
    filtered[
        filtered["order_type"] == "Night"
    ]
    .groupby("city")
    .agg(
        night_orders=("order_id", "count"),
        total_cm=("final_cm", "sum")
    )
    .reset_index()
)

if not night_summary.empty:

    night_summary["cm_per_order"] = (
        night_summary["total_cm"]
        / night_summary["night_orders"]
    )

    fig_night = px.bar(
        night_summary.sort_values("cm_per_order"),
        x="city",
        y="cm_per_order",
        color="cm_per_order",
        color_continuous_scale="RdYlGn",
        text_auto=".2f",
        title="Night Contribution Margin per Order by City",
        template="plotly_dark"
    )

    fig_night.add_hline(
        y=0,
        line_dash="dash",
        line_color="white"
    )

    fig_night.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=430,
        xaxis_title="City",
        yaxis_title="Night CM per Order (₹)"
    )

    st.plotly_chart(
        fig_night,
        use_container_width=True
    )

    st.dataframe(
        night_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No night orders available for the selected filters.")


st.divider()


# =========================================================
# HOUR BAND ANALYSIS
# =========================================================

st.markdown("## 🕒 Hour-Band Profitability")

hour_summary = (
    filtered.groupby("hour_band")
    .agg(
        orders=("order_id", "count"),
        total_cm=("final_cm", "sum"),
        net_revenue=("net_revenue", "sum")
    )
    .reset_index()
)

hour_summary["cm_per_order"] = (
    hour_summary["total_cm"] /
    hour_summary["orders"]
)

fig_hour = px.bar(
    hour_summary,
    x="hour_band",
    y="total_cm",
    color="hour_band",
    text_auto=".3s",
    title="Contribution Margin by Time Period",
    template="plotly_dark"
)

fig_hour.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    height=430,
    xaxis_title="Time Period",
    yaxis_title="Contribution Margin (₹)"
)

st.plotly_chart(
    fig_hour,
    use_container_width=True
)

st.dataframe(
    hour_summary.round(2),
    use_container_width=True,
    hide_index=True
)

st.divider()


# =========================================================
# WEEKLY BUSINESS TRENDS
# =========================================================

st.markdown("## 📅 Weekly Business Trends")

weekly_summary = (
    filtered.groupby(["week", "order_type"])
    .agg(
        orders=("order_id", "count"),
        contribution_margin=("final_cm", "sum"),
        net_revenue=("net_revenue", "sum")
    )
    .reset_index()
)

col1, col2 = st.columns(2)

with col1:

    fig_weekly_orders = px.line(
        weekly_summary,
        x="week",
        y="orders",
        color="order_type",
        markers=True,
        title="Weekly Orders: Day vs Night",
        template="plotly_dark"
    )

    fig_weekly_orders.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=420,
        xaxis_title="Week",
        yaxis_title="Orders"
    )

    st.plotly_chart(
        fig_weekly_orders,
        use_container_width=True
    )


with col2:

    fig_weekly_cm = px.line(
        weekly_summary,
        x="week",
        y="contribution_margin",
        color="order_type",
        markers=True,
        title="Weekly Contribution Margin: Day vs Night",
        template="plotly_dark"
    )

    fig_weekly_cm.add_hline(
        y=0,
        line_dash="dash",
        line_color="white"
    )

    fig_weekly_cm.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=420,
        xaxis_title="Week",
        yaxis_title="Contribution Margin (₹)"
    )

    st.plotly_chart(
        fig_weekly_cm,
        use_container_width=True
    )


st.divider()


# =========================================================
# FREE DELIVERY EXPERIMENT
# =========================================================

st.markdown("## 🧪 Night-only Free Delivery Experiment")

experiment_data = filtered[
    filtered["order_type"] == "Night"
].copy()

if not experiment_data.empty:

    experiment_summary = (
        experiment_data.groupby("experiment_group")
        .agg(
            orders=("order_id", "count"),
            customers=("customer_id", "nunique"),
            total_gmv=("gmv", "sum"),
            net_revenue=("net_revenue", "sum"),
            variable_cm=("variable_cm", "sum"),
            refund_impact=("refund_impact", "sum"),
            final_cm=("final_cm", "sum")
        )
        .reset_index()
    )

    experiment_summary["aov"] = (
        experiment_summary["total_gmv"]
        / experiment_summary["orders"]
    )

    experiment_summary["final_cm_per_order"] = (
        experiment_summary["final_cm"]
        / experiment_summary["orders"]
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_exp_orders = px.bar(
            experiment_summary,
            x="experiment_group",
            y="orders",
            color="experiment_group",
            text_auto=True,
            title="Night Orders by Experiment Group",
            template="plotly_dark"
        )

        fig_exp_orders.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            height=400
        )

        st.plotly_chart(
            fig_exp_orders,
            use_container_width=True
        )

    with col2:

        fig_exp_cm = px.bar(
            experiment_summary,
            x="experiment_group",
            y="final_cm_per_order",
            color="final_cm_per_order",
            color_continuous_scale="RdYlGn",
            text_auto=".2f",
            title="Final CM per Order by Experiment Group",
            template="plotly_dark"
        )

        fig_exp_cm.add_hline(
            y=0,
            line_dash="dash",
            line_color="white"
        )

        fig_exp_cm.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            height=400
        )

        st.plotly_chart(
            fig_exp_cm,
            use_container_width=True
        )

    st.markdown("### Experiment Performance Details")

    st.dataframe(
        experiment_summary.round(2),
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Note: This table describes the selected orders. "
        "It does not calculate experiment conversion rates because "
        "the denominator requires all assigned customers, including "
        "customers who placed zero orders."
    )

else:
    st.info("No night experiment records for the selected filters.")


st.divider()


# =========================================================
# CUSTOMER BEHAVIOUR
# =========================================================

st.markdown("## 👥 Customer Behaviour")

customer_summary = (
    filtered.groupby("customer_id")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        total_cm=("final_cm", "sum")
    )
    .reset_index()
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Unique Customers",
    f"{filtered['customer_id'].nunique():,}"
)

col2.metric(
    "Repeat Customers",
    f"{(customer_summary['total_orders'] >= 2).sum():,}"
)

col3.metric(
    "Average Orders per Customer",
    f"{customer_summary['total_orders'].mean():.2f}"
)

fig_customer = px.histogram(
    customer_summary,
    x="total_orders",
    nbins=20,
    title="Customer Order Frequency Distribution",
    template="plotly_dark"
)

fig_customer.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    height=380,
    xaxis_title="Number of Orders",
    yaxis_title="Number of Customers"
)

st.plotly_chart(
    fig_customer,
    use_container_width=True
)

st.divider()


# =========================================================
# ORDER-LEVEL DRILL DOWN
# =========================================================

st.markdown("## 🔍 Order-Level Data Explorer")

st.caption(
    "Explore individual orders and investigate revenue, "
    "refund impact and contribution margin."
)

display_columns = [
    "order_id",
    "customer_id",
    "city",
    "order_type",
    "hour_band",
    "week",
    "experiment_group",
    "gmv",
    "net_revenue",
    "refund_impact",
    "store_cost_per_order",
    "final_cm"
]

available_columns = [
    col for col in display_columns
    if col in filtered.columns
]

st.dataframe(
    filtered[available_columns].sort_values(
        "final_cm",
        ascending=True
    ),
    use_container_width=True,
    hide_index=True
)

# Download filtered data
csv_data = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv_data,
    file_name="zippto_filtered_analysis.csv",
    mime="text/csv"
)


# =========================================================
# BUSINESS INSIGHTS
# =========================================================

st.divider()

st.markdown("## 💡 Business Insights")

night_overall = df[
    df["order_type"] == "Night"
]

day_overall = df[
    df["order_type"] == "Day"
]

night_cm_order = (
    night_overall["final_cm"].sum()
    / len(night_overall)
    if len(night_overall) else 0
)

day_cm_order = (
    day_overall["final_cm"].sum()
    / len(day_overall)
    if len(day_overall) else 0
)

st.markdown(f"""
<div class="info-card">

<h3>🌙 Night-time Profitability</h3>

<p>
Night contribution margin per order:
<b>₹{night_cm_order:,.2f}</b>
</p>

<p>
Day contribution margin per order:
<b>₹{day_cm_order:,.2f}</b>
</p>

<p>
The comparison highlights the profitability gap between
night-time and daytime operations.
</p>

</div>
""", unsafe_allow_html=True)


st.markdown("""
<div class="info-card">

<h3>🎯 Recommended Business Actions</h3>

<ul>
<li>Investigate high-cost night operations city by city.</li>
<li>Review rider costs and late-night delivery economics.</li>
<li>Evaluate targeted incentives instead of blanket free delivery.</li>
<li>Monitor repeat customers and weekly experiment performance.</li>
<li>Prioritise improving contribution margin, not just order volume.</li>
</ul>

</div>
""", unsafe_allow_html=True)


# =========================================================
# FOOTER
# =========================================================

st.markdown("""
<br><br>
<hr>

<div style="text-align:center; color:#94a3b8;">

<p><b>🌙 ZIPPTO NIGHT OWL</b></p>

<p>Late-Night Order Profitability Intelligence | 2026</p>

<p>Built with Python · Streamlit · Pandas · Plotly</p>

</div>
""", unsafe_allow_html=True)