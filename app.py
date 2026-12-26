import streamlit as st
import pandas as pd
import plotly.express as px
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
# CUSTOM THEME
# =========================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg,
        #080d20 0%,
        #151936 45%,
        #21183d 100%
    );
    color: #f1f5f9;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

h1, h2, h3 {
    color: #f8fafc !important;
}

p, label {
    color: #cbd5e1 !important;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #11182e,
        #21183d
    );
}

div[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        rgba(64, 57, 119, 0.85),
        rgba(45, 35, 91, 0.95)
    );
    border: 1px solid rgba(139, 130, 255, 0.35);
    padding: 20px;
    border-radius: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #c4b5fd !important;
}

div[data-testid="stMetricValue"] {
    color: white !important;
    font-weight: 800;
}

.info-card {
    background: rgba(79, 70, 229, 0.15);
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

    file_path = (
        Path(__file__).parent
        / "data"
        / "processed"
        / "dashboard_orders.csv"
    )

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    data = pd.read_csv(file_path)

    required_columns = [
        "city",
        "order_type",
        "hour_band",
        "week",
        "experiment_group",
        "gmv",
        "net_revenue",
        "final_cm",
        "variable_cm",
        "refund_impact",
        "store_cost_per_order",
        "created_at_ist",
        "order_date"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns in CSV: {missing_columns}"
        )

    # Date conversion
    data["created_at_ist"] = pd.to_datetime(
        data["created_at_ist"],
        errors="coerce"
    )

    data["order_date"] = pd.to_datetime(
        data["order_date"],
        errors="coerce"
    )

    # Numeric conversion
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
        "delivered_minutes",
        "rider_cost_per_order",
        "packaging_cost"
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col],
                errors="coerce"
            )

    # Clean filter values
    for col in [
        "city",
        "hour_band",
        "week",
        "experiment_group",
        "order_type"
    ]:
        data[col] = (
            data[col]
            .fillna("Unknown")
            .astype(str)
        )

    return data


try:
    df = load_data()

except Exception as error:
    st.error(f"Dashboard loading error: {error}")
    st.stop()


# =========================================================
# HEADER
# =========================================================

st.markdown("""
<h1 style="font-size:42px; margin-bottom:0;">
🌙 ZIPPTO NIGHT OWL
</h1>

<h3 style="color:#c4b5fd !important;">
Late-Night Order Profitability Intelligence
</h3>

<p>
An interactive business intelligence dashboard to analyse
late-night orders, contribution margin, operational costs
and experiment performance.
</p>
""", unsafe_allow_html=True)

st.divider()


# =========================================================
# SIDEBAR FILTERS
# =========================================================

st.sidebar.title("🌙 Night Owl")
st.sidebar.caption("Business Intelligence Dashboard")
st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

# City filter
cities = sorted(df["city"].unique())

# Hour band filter
hour_order = [
    "Night",
    "Early Morning",
    "Day",
    "Late Night"
]

available_hours = df["hour_band"].unique().tolist()

hour_bands = [
    h for h in hour_order
    if h in available_hours
]

hour_bands += [
    h for h in available_hours
    if h not in hour_bands
]

# Week filter
weeks = sorted(df["week"].unique())

# Experiment filter
groups = sorted(df["experiment_group"].unique())

# Initialize filter states
if "city_filter" not in st.session_state:
    st.session_state["city_filter"] = cities

if "hour_filter" not in st.session_state:
    st.session_state["hour_filter"] = hour_bands

if "week_filter" not in st.session_state:
    st.session_state["week_filter"] = weeks

if "group_filter" not in st.session_state:
    st.session_state["group_filter"] = groups

# Reset callback
def reset_filters():
    st.session_state["city_filter"] = cities
    st.session_state["hour_filter"] = hour_bands
    st.session_state["week_filter"] = weeks
    st.session_state["group_filter"] = groups

# City filter
selected_cities = st.sidebar.multiselect(
    "Select City",
    options=cities,
    key="city_filter"
)

# Hour band filter
selected_hours = st.sidebar.multiselect(
    "Select Hour Band",
    options=hour_bands,
    key="hour_filter"
)

# Week filter
selected_weeks = st.sidebar.multiselect(
    "Select Week",
    options=weeks,
    key="week_filter"
)

# Experiment filter
selected_groups = st.sidebar.multiselect(
    "Experiment Group",
    options=groups,
    key="group_filter"
)

# Reset filters
st.sidebar.button(
    "Reset All Filters",
    on_click=reset_filters
)

st.sidebar.divider()

st.sidebar.markdown("""
**Time Period**

🌙 Night: 00:00–03:59

🌅 Early Morning: 04:00–05:59

☀️ Day: 06:00–21:59

🌆 Late Night: 22:00–23:59
""")

st.sidebar.caption("Zippto Analytics | 2026")


# =========================================================
# APPLY FILTERS
# =========================================================

filtered = df[
    df["city"].isin(selected_cities)
    & df["hour_band"].isin(selected_hours)
    & df["week"].isin(selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

st.markdown(
    f"### Showing {len(filtered):,} orders "
    f"out of {len(df):,} total records"
)

if filtered.empty:
    st.warning(
        "No records found. Please change your filters."
    )
    st.stop()


# =========================================================
# BUSINESS PERFORMANCE KPIs
# =========================================================

st.markdown("## 📊 Business Performance")

total_orders = len(filtered)

total_gmv = filtered["gmv"].sum()

total_net_revenue = filtered["net_revenue"].sum()

total_cm = filtered["final_cm"].sum()

avg_order_value = (
    total_gmv / total_orders
    if total_orders else 0
)

cm_per_order = (
    total_cm / total_orders
    if total_orders else 0
)

# Delivery performance
if (
    "delivered_minutes" in filtered.columns
    and "promised_minutes" in filtered.columns
):
    valid_delivery = filtered.dropna(
        subset=[
            "delivered_minutes",
            "promised_minutes"
        ]
    )

    on_time_rate = (
        (
            valid_delivery["delivered_minutes"]
            <= valid_delivery["promised_minutes"]
        ).mean() * 100
        if len(valid_delivery) else 0
    )
else:
    on_time_rate = 0

# Refund rate
refund_count = (
    filtered["refund_impact"] != 0
).sum()

refund_rate = (
    refund_count / total_orders * 100
    if total_orders else 0
)

# KPI row 1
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

# KPI row 2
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
    "Refund Rate",
    f"{refund_rate:.2f}%"
)

c8.metric(
    "On-Time Delivery",
    f"{on_time_rate:.2f}%"
)

st.divider()


# =========================================================
# CITY-WISE PERFORMANCE
# =========================================================

st.markdown("## 🏙️ City-wise Business Performance")

city_summary = (
    filtered.groupby("city")
    .agg(
        orders=("city", "size"),
        total_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        total_cm=("final_cm", "sum")
    )
    .reset_index()
)

city_summary["cm_per_order"] = (
    city_summary["total_cm"]
    / city_summary["orders"]
)

col1, col2 = st.columns(2)

with col1:

    fig_city = px.bar(
        city_summary.sort_values(
            "total_cm",
            ascending=False
        ),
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

night_data = filtered[
    filtered["order_type"] == "Night"
].copy()

if not night_data.empty:

    night_summary = (
        night_data.groupby("city")
        .agg(
            night_orders=("city", "size"),
            total_gmv=("gmv", "sum"),
            total_revenue=("net_revenue", "sum"),
            total_cm=("final_cm", "sum")
        )
        .reset_index()
    )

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
        title="Night CM per Order by City",
        template="plotly_dark"
    )

    fig_night.add_hline(
        y=0,
        line_dash="dash"
    )

    fig_night.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=430,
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
    st.info("No night orders for the selected filters.")

st.divider()


# =========================================================
# HOUR-BAND ANALYSIS
# =========================================================

st.markdown("## 🕒 Hour-Band Profitability")

hour_summary = (
    filtered.groupby("hour_band")
    .agg(
        orders=("city", "size"),
        total_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        total_cm=("final_cm", "sum")
    )
    .reset_index()
)

hour_summary["cm_per_order"] = (
    hour_summary["total_cm"]
    / hour_summary["orders"]
)

hour_summary["hour_band"] = pd.Categorical(
    hour_summary["hour_band"],
    categories=hour_order,
    ordered=True
)

hour_summary = hour_summary.sort_values("hour_band")

fig_hour = px.bar(
    hour_summary,
    x="hour_band",
    y="total_cm",
    color="hour_band",
    text_auto=".3s",
    title="Contribution Margin by Time Period",
    template="plotly_dark"
)

fig_hour.add_hline(
    y=0,
    line_dash="dash"
)

fig_hour.update_layout(
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    height=430,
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
        orders=("city", "size"),
        contribution_margin=("final_cm", "sum"),
        net_revenue=("net_revenue", "sum")
    )
    .reset_index()
)

weekly_summary = weekly_summary.sort_values("week")

col1, col2 = st.columns(2)

with col1:

    fig_week_orders = px.line(
        weekly_summary,
        x="week",
        y="orders",
        color="order_type",
        markers=True,
        title="Weekly Orders: Day vs Night",
        template="plotly_dark"
    )

    fig_week_orders.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=420,
        xaxis_title="Week",
        yaxis_title="Orders"
    )

    st.plotly_chart(
        fig_week_orders,
        use_container_width=True
    )

with col2:

    fig_week_cm = px.line(
        weekly_summary,
        x="week",
        y="contribution_margin",
        color="order_type",
        markers=True,
        title="Weekly Contribution Margin",
        template="plotly_dark"
    )

    fig_week_cm.add_hline(
        y=0,
        line_dash="dash"
    )

    fig_week_cm.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=420,
        xaxis_title="Week",
        yaxis_title="Contribution Margin (₹)"
    )

    st.plotly_chart(
        fig_week_cm,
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
            orders=("city", "size"),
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
            line_dash="dash"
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
        "This table compares orders and financial performance "
        "among customers who placed night orders. Conversion "
        "rates require the assigned-customer denominator, "
        "including customers who placed zero orders. "
        "That denominator is not included in this sanitized "
        "dashboard dataset."
    )

else:
    st.info("No experiment records for the selected filters.")

st.divider()


# =========================================================
# CUSTOMER BEHAVIOUR
# =========================================================

st.markdown("## 👥 Customer Behaviour")

st.info(
    "Customer-level identifiers have intentionally been "
    "excluded from the public dashboard dataset. Therefore, "
    "unique customers, repeat-customer rate and customer-level "
    "frequency analysis are not calculated here. "
    "These results are covered in the detailed analysis report."
)

st.divider()


# =========================================================
# ORDER-LEVEL DATA EXPLORER
# =========================================================

st.markdown("## 🔍 Order-Level Data Explorer")

st.caption(
    "Explore order-level financial performance "
    "using the available non-identifying fields."
)

display_columns = [
    "city",
    "created_at_ist",
    "order_type",
    "hour",
    "hour_band",
    "week",
    "experiment_group",
    "gmv",
    "discount",
    "delivery_fee",
    "net_revenue",
    "rider_cost_per_order",
    "packaging_cost",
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

csv_data = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv_data,
    file_name="zippto_filtered_analysis.csv",
    mime="text/csv"
)

st.divider()


# =========================================================
# BUSINESS INSIGHTS
# =========================================================

st.markdown("## 💡 Business Insights")

night_overall = filtered[
    filtered["order_type"] == "Night"
]

day_overall = filtered[
    filtered["order_type"] == "Day"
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
The comparison highlights the profitability gap
between night-time and daytime operations
under the selected filters.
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
<li>Monitor weekly experiment performance.</li>
<li>Prioritise contribution margin, not just order volume.</li>
</ul>

</div>
""", unsafe_allow_html=True)


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="text-align:center; color:#94a3b8;">

<p><b>🌙 ZIPPT0 NIGHT OWL</b></p>

<p>Late-Night Order Profitability Intelligence | 2026</p>

<p>Built with Python · Streamlit · Pandas · Plotly</p>

</div>
""", unsafe_allow_html=True)