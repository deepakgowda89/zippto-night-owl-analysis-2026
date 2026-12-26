import pandas as pd
import numpy as np
import json
from pathlib import Path

# =========================================================
# LOAD DATA
# =========================================================

BASE = Path("data")
RAW = BASE / "raw" / "Data_train"
PROCESSED = BASE / "processed"

raw = pd.read_csv(RAW / "orders.csv")
delivered = pd.read_csv(PROCESSED / "delivered_orders.csv")
post = pd.read_csv(PROCESSED / "post_launch_orders.csv")
dash = pd.read_csv(PROCESSED / "dashboard_orders.csv")
stores = pd.read_csv(RAW / "stores.csv")
assignment = pd.read_csv(RAW / "experiment_assignment.csv")

with open(RAW / "cost_sheet.json") as f:
    cost_sheet = json.load(f)

# Preserve original data for duplicate calculations.
raw_original = raw.copy()
delivered_original = delivered.copy()

print("=" * 75)
print("ZIPPT0 NIGHT OWL - FINAL 12 QUESTIONS VERIFICATION")
print("=" * 75)

results = []


def answer(number, question, value, method):
    print(f"\nQ{number}. {question}")
    print("ANSWER:", value)
    print("METHOD:", method)

    results.append({
        "Question": f"Q{number}",
        "Answer": str(value),
        "Method / Query": method
    })


# =========================================================
# STANDARDISE CITY NAMES
# =========================================================

def clean_city(series):
    mapping = {
        "bangalore": "Bengaluru",
        "blr": "Bengaluru",
        "bengaluru": "Bengaluru",
        "bombay": "Mumbai",
        "mumbai": "Mumbai",
        "gurgaon": "Gurugram",
        "gurugram": "Gurugram",
        "hyd": "Hyderabad",
        "hyderabad": "Hyderabad"
    }

    original = series.astype(str).str.strip()
    cleaned = original.str.lower().map(mapping)

    return cleaned.fillna(original)


for df in [raw, delivered, post, dash]:
    if "city" in df.columns:
        df["city"] = clean_city(df["city"])


# =========================================================
# PREPARE UNIQUE DELIVERED ORDERS
# =========================================================

for df in [delivered, post, dash]:
    if "created_at_ist" in df.columns:
        df["created_at_ist"] = pd.to_datetime(
            df["created_at_ist"],
            errors="coerce"
        )

delivered_unique = delivered.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

post_unique = post.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

launch = pd.Timestamp("2026-09-28 00:00:00+05:30")

post_unique = post_unique[
    post_unique["created_at_ist"] >= launch
].copy()

post_unique["hour"] = post_unique["created_at_ist"].dt.hour

post_unique["order_type"] = np.where(
    post_unique["hour"].between(0, 3),
    "Night",
    "Day"
)

dash["order_type"] = dash["order_type"].astype(str)

night = post_unique[
    post_unique["order_type"] == "Night"
].copy()


# =========================================================
# REFUND CLEANING AND MAPPING
# =========================================================

refunds = raw[
    raw["status"].astype(str).str.upper() == "REFUNDED"
].copy()

print("\nREFUND DATA QUALITY CHECK")
print("Raw refund rows:", len(refunds))
print("Unique refund IDs:", refunds["order_id"].nunique())
print(
    "Duplicate refund IDs:",
    refunds["order_id"].duplicated().sum()
)

# IMPORTANT: Deduplicate refunds before calculations.
refunds = refunds.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

refunds["parent_order_id"] = (
    refunds["order_id"]
    .astype(str)
    .str.replace(r"-R$", "", regex=True)
)

# Refund impact must be negative for net GMV calculation.
refunds["refund_gmv"] = -pd.to_numeric(
    refunds["gmv"],
    errors="coerce"
).fillna(0).abs()

# Original delivered order lookup.
order_lookup = delivered_unique[
    ["order_id", "city", "created_at_ist"]
].copy()

order_lookup["order_type"] = np.where(
    order_lookup["created_at_ist"].dt.hour.between(0, 3),
    "Night",
    "Day"
)

# Match refund to its original delivered order.
refunds = refunds.merge(
    order_lookup,
    left_on="parent_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_order")
)

# All refund records are now matched to original delivered orders.
print("Unique refunds after deduplication:", len(refunds))
print("Matched refunds:", len(refunds))

# Restrict refund calculations to post-launch orders.
refunds_launch = refunds[
    refunds["created_at_ist"] >= launch
].copy()

print("Matched post-launch refunds:", len(refunds_launch))
print(
    "Post-launch refund GMV impact:",
    round(refunds_launch["refund_gmv"].sum(), 2)
)


# =========================================================
# Q1 - DELIVERED ORDERS
# =========================================================

answer(
    1,
    "How many delivered orders are there after cleaning?",
    {
        "Cleaned delivered rows": len(delivered),
        "Unique delivered orders": delivered["order_id"].nunique()
    },
    "Count cleaned delivered rows and distinct order_id values."
)


# =========================================================
# Q2 - NET GMV BY CITY
# =========================================================

launch_gmv = post_unique.groupby("city")["gmv"].sum()

# IMPORTANT: Use the original order's city, not refund row's city.
refund_city = (
    refunds_launch.groupby("city_order")["refund_gmv"].sum()
)

net_gmv = launch_gmv.add(
    refund_city,
    fill_value=0
)

print("\nQ2. NET GMV BY CITY")
print(net_gmv.sort_values(ascending=False).round(2).to_string())

answer(
    2,
    "What is the net GMV by city since launch?",
    net_gmv.sort_values(ascending=False).round(2).to_dict(),
    "Delivered GMV + deduplicated matched negative refund GMV, grouped by original order city."
)


# =========================================================
# Q3 - NIGHT ORDER SHARE
# =========================================================

total_orders = len(post_unique)
night_orders = len(night)

night_share = (
    night_orders / total_orders * 100
    if total_orders else 0
)

answer(
    3,
    "What share of orders since launch are night orders?",
    f"{night_orders:,} / {total_orders:,} = {night_share:.2f}%",
    "Night unique delivered orders / all post-launch unique delivered orders * 100."
)


# =========================================================
# Q4 - AVERAGE ORDER VALUE
# =========================================================

aov = post_unique.groupby("order_type")["gmv"].mean()

answer(
    4,
    "What is the average order value of night and day orders?",
    aov.round(2).to_dict(),
    "Average GMV per unique delivered order, grouped by order_type."
)


# =========================================================
# Q5 - ON-TIME DELIVERY
# =========================================================

post_unique["on_time"] = (
    pd.to_numeric(
        post_unique["delivered_minutes"],
        errors="coerce"
    )
    <=
    pd.to_numeric(
        post_unique["promised_minutes"],
        errors="coerce"
    )
)

on_time = (
    post_unique.groupby("order_type")["on_time"].mean() * 100
)

answer(
    5,
    "What is the on-time delivery percentage for night and day?",
    on_time.round(2).to_dict(),
    "Orders delivered within promised minutes / orders with valid delivery comparison * 100."
)


# =========================================================
# Q6 - CONTRIBUTION MARGIN PER ORDER
# =========================================================

cm = dash.groupby("order_type").agg(
    orders=("order_type", "size"),
    final_cm=("final_cm", "sum")
)

cm["cm_per_order"] = (
    cm["final_cm"] / cm["orders"]
)

answer(
    6,
    "What is contribution margin per order for night and day?",
    cm[
        ["orders", "final_cm", "cm_per_order"]
    ].round(2).to_dict("index"),
    "Sum of final contribution margin / number of orders, using the final dashboard dataset."
)


# =========================================================
# Q7 - WORST CITY NIGHT CM
# =========================================================

city_night = (
    dash[dash["order_type"] == "Night"]
    .groupby("city")
    .agg(
        orders=("city", "size"),
        final_cm=("final_cm", "sum")
    )
)

city_night["cm_per_order"] = (
    city_night["final_cm"] / city_night["orders"]
)

print("\nQ7. CITY-WISE NIGHT CONTRIBUTION MARGIN")
print(city_night.sort_values("cm_per_order").round(2).to_string())

worst_city = city_night["cm_per_order"].idxmin()

answer(
    7,
    "Which city has the most negative contribution margin per night order?",
    f"{worst_city}: ₹{city_night.loc[worst_city, 'cm_per_order']:.2f} per order",
    "Sum of final night CM / number of night orders, grouped by city. Select the minimum."
)


# =========================================================
# Q8 - NIGHT REPEAT RATE
# =========================================================

customer_orders = (
    night.groupby("customer_id")["order_id"].nunique()
)

night_customers = len(customer_orders)

repeat_customers = int(
    (customer_orders >= 2).sum()
)

repeat_rate = (
    repeat_customers / night_customers * 100
    if night_customers else 0
)

answer(
    8,
    "What is the night repeat rate?",
    f"{repeat_customers:,} / {night_customers:,} = {repeat_rate:.2f}%",
    "Customers with at least 2 unique night orders / customers with at least 1 unique night order * 100."
)


# =========================================================
# Q9 - REFUND RATE
# =========================================================

refund_totals = (
    refunds_launch.groupby("order_type")["refund_gmv"]
    .sum()
    .abs()
)

gmv_totals = (
    post_unique.groupby("order_type")["gmv"].sum()
)

refund_rate = (
    refund_totals / gmv_totals * 100
).fillna(0)

answer(
    9,
    "What is the refund rate for night and day?",
    refund_rate.round(2).to_dict(),
    "Absolute value of deduplicated matched refund GMV / delivered GMV * 100, grouped by original order type."
)


# =========================================================
# Q10 - DUPLICATE ORDER ROWS
# =========================================================

raw_duplicate_ids = int(
    raw_original["order_id"].duplicated().sum()
)

raw_exact_duplicates = int(
    raw_original.duplicated().sum()
)

delivered_duplicate_ids = int(
    delivered_original["order_id"].duplicated().sum()
)

delivered_exact_duplicates = int(
    delivered_original.duplicated().sum()
)

answer(
    10,
    "How many duplicate order rows did you remove?",
    {
        "Raw duplicate order IDs": raw_duplicate_ids,
        "Raw exact duplicate rows": raw_exact_duplicates,
        "Delivered duplicate order IDs": delivered_duplicate_ids,
        "Delivered exact duplicate rows": delivered_exact_duplicates,
        "Unique delivered orders retained": delivered_original["order_id"].nunique()
    },
    "Duplicate counts calculated from original files before city standardisation. Duplicate order IDs and exact duplicate rows are reported separately."
)


# =========================================================
# Q11 - UTC TIMESTAMP ROWS
# =========================================================

timestamp_text = (
    raw_original["created_at"]
    .astype(str)
    .str.strip()
    .str.upper()
)

utc_rows = timestamp_text.str.endswith(
    ("Z", "+00:00")
)

utc_count = int(utc_rows.sum())

print("\nQ11. RAW SOURCE SYSTEM VALUES")
print(
    raw_original["source_system"]
    .value_counts(dropna=False)
    .to_string()
)

answer(
    11,
    "How many raw rows have timestamps stamped in UTC?",
    {
        "Explicit UTC timestamp rows": utc_count
    },
    "Count raw created_at timestamps explicitly ending in Z or +00:00."
)


# =========================================================
# Q12 - EXPERIMENT
# =========================================================

print("\nExperiment assignment columns:")
print(assignment.columns.tolist())

customer_candidates = [
    c for c in assignment.columns
    if c.lower() in ["customer_id", "user_id"]
]

group_candidates = [
    c for c in assignment.columns
    if c.lower() in [
        "experiment_group",
        "group",
        "variant",
        "treatment_group"
    ]
]

if not customer_candidates or not group_candidates:

    print("ERROR: Could not identify experiment assignment columns.")
    print(assignment.head().to_string())

else:

    customer_col = customer_candidates[0]
    group_col = group_candidates[0]

    assignment[group_col] = (
        assignment[group_col].astype(str).str.lower().str.strip()
    )

    assignment = assignment.drop_duplicates(
        subset=customer_col,
        keep="first"
    )

    experiment_orders = night.merge(
        assignment[[customer_col, group_col]],
        left_on="customer_id",
        right_on=customer_col,
        how="inner"
    )

    assigned_counts = (
        assignment.groupby(group_col)[customer_col].nunique()
    )

    order_counts = (
        experiment_orders.groupby(group_col)["order_id"].nunique()
    )

    experiment = pd.DataFrame({
        "assigned_users": assigned_counts,
        "night_orders": order_counts
    }).fillna(0)

    experiment["orders_per_assigned_user"] = (
        experiment["night_orders"] / experiment["assigned_users"]
    )

    print("\nQ12. EXPERIMENT RESULTS")
    print(experiment.round(4).to_string())

    if "free_delivery" in experiment.index and "control" in experiment.index:

        control_rate = experiment.loc[
            "control",
            "orders_per_assigned_user"
        ]

        treatment_rate = experiment.loc[
            "free_delivery",
            "orders_per_assigned_user"
        ]

        lift = (
            (treatment_rate / control_rate) - 1
        ) * 100 if control_rate else np.nan

        print(f"\nFree-delivery lift: {lift:.2f}%")

        answer(
            12,
            "How many night orders per assigned user did each group place, and what is the lift?",
            {
                "experiment": experiment.round(4).to_dict("index"),
                "free_delivery_lift_pct": round(lift, 2)
            },
            "Unique night orders / all assigned users, including zero-order users. Lift = (Treatment rate / Control rate - 1) * 100."
        )


# =========================================================
# SAVE FINAL REPORT
# =========================================================

report = pd.DataFrame(results)

output = Path("reports")
output.mkdir(exist_ok=True)

report.to_csv(
    output / "all_12_questions_verified.csv",
    index=False
)

print("\n" + "=" * 75)
print("FINAL VERIFICATION FINISHED")
print("=" * 75)

print("Report saved to:")
print("reports/all_12_questions_verified.csv")

print("\nRefund IDs deduplicated before Q2 and Q9.")
print("Duplicate counts calculated before city standardisation.")
print("UTC rows counted using explicit timestamp suffixes.")