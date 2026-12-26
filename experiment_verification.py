import pandas as pd
import numpy as np
from pathlib import Path
from scipy import stats

# ============================================================
# ZIPPTO NIGHT OWL
# EXPERIMENT VERIFICATION - FINAL VERSION
# ============================================================

RAW = Path("data/raw/Data_train")
PROCESSED = Path("data/processed")
REPORTS = Path("reports")

REPORTS.mkdir(exist_ok=True)

IST = "Asia/Kolkata"
BOOTSTRAPS = 10000
RANDOM_SEED = 42

print("=" * 75)
print("ZIPPTO NIGHT OWL - EXPERIMENT VERIFICATION")
print("=" * 75)


# ============================================================
# 1. TIMESTAMP HANDLING
# ============================================================

def parse_ist(series):
    """
    Parse timestamps safely.

    Naive timestamps are treated as IST.
    Timezone-aware timestamps are converted to IST.
    """

    def convert_one(value):
        if pd.isna(value):
            return pd.NaT

        timestamp = pd.Timestamp(value)

        if timestamp.tzinfo is None:
            return timestamp.tz_localize(IST)

        return timestamp.tz_convert(IST)

    converted = series.map(convert_one)

    return pd.to_datetime(
        converted,
        errors="coerce",
        utc=True
    ).dt.tz_convert(IST)


# ============================================================
# 2. LOAD DATA
# ============================================================

orders = pd.read_csv(
    PROCESSED / "post_launch_orders.csv"
)

assignment = pd.read_csv(
    RAW / "experiment_assignment.csv"
)

required_order_columns = [
    "order_id",
    "customer_id",
    "created_at_ist"
]

required_assignment_columns = [
    "customer_id",
    "experiment_group",
    "assigned_at"
]

for column in required_order_columns:
    if column not in orders.columns:
        raise ValueError(
            f"Missing order column: {column}"
        )

for column in required_assignment_columns:
    if column not in assignment.columns:
        raise ValueError(
            f"Missing assignment column: {column}"
        )


# ============================================================
# 3. CLEAN DATA
# ============================================================

orders["created_at_ist"] = parse_ist(
    orders["created_at_ist"]
)

assignment["assigned_at"] = parse_ist(
    assignment["assigned_at"]
)

orders = orders.dropna(
    subset=[
        "order_id",
        "customer_id",
        "created_at_ist"
    ]
).copy()

assignment = assignment.dropna(
    subset=[
        "customer_id",
        "assigned_at",
        "experiment_group"
    ]
).copy()

# Keep one assignment per customer.
assignment["experiment_group"] = (
    assignment["experiment_group"]
    .astype(str)
    .str.strip()
    .str.lower()
)

assignment = assignment[
    assignment["experiment_group"].isin(
        ["control", "free_delivery"]
    )
].copy()

if assignment["customer_id"].duplicated().any():
    raise ValueError(
        "A customer has multiple experiment assignments. "
        "Investigate assignment data before continuing."
    )

# Deduplicate orders.
orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

# Night = 00:00 to 03:59 IST.
orders["hour"] = orders["created_at_ist"].dt.hour

night = orders[
    orders["hour"].between(0, 3)
].copy()

if night.empty:
    raise ValueError("No night orders found.")

if assignment.empty:
    raise ValueError("No valid experiment assignments found.")

# Observation window.
observation_start = orders["created_at_ist"].min()

observation_end_exclusive = (
    orders["created_at_ist"].max().normalize()
    + pd.Timedelta(days=1)
)

print("\nDATA VALIDATION")
print("-" * 75)

print("Unique post-launch orders:", len(orders))
print("Unique night orders:", len(night))
print("Assigned customers:", assignment["customer_id"].nunique())

print("Observation starts:", observation_start)
print("Observation ends:", observation_end_exclusive)

print(
    "Assignment date range:",
    assignment["assigned_at"].min(),
    "to",
    assignment["assigned_at"].max()
)


# ============================================================
# 4. RANDOMISATION BALANCE
# ============================================================

print("\n1. RANDOMISATION BALANCE")
print("-" * 75)

group_sizes = assignment["experiment_group"].value_counts()

control_n = int(group_sizes.get("control", 0))
treatment_n = int(group_sizes.get("free_delivery", 0))

total_n = control_n + treatment_n

print("Control users:", control_n)
print("Free-delivery users:", treatment_n)
print("Total users:", total_n)

if control_n == 0 or treatment_n == 0:
    raise ValueError("One experiment group has no assigned users.")

allocation_p = stats.chisquare(
    [control_n, treatment_n],
    f_exp=[total_n / 2, total_n / 2]
).pvalue

print(
    "Control allocation:",
    round(control_n / total_n * 100, 2),
    "%"
)

print(
    "Treatment allocation:",
    round(treatment_n / total_n * 100, 2),
    "%"
)

print("Allocation p-value:", allocation_p)

if allocation_p >= 0.05:
    print("No significant deviation from 50:50 allocation.")
else:
    print("Group allocation differs significantly from 50:50.")


# ============================================================
# 5. MATCH ORDERS TO ASSIGNMENTS
# ============================================================

print("\n2. POST-ASSIGNMENT ORDER MATCHING")
print("-" * 75)

order_assignment = night.merge(
    assignment[
        [
            "customer_id",
            "experiment_group",
            "assigned_at"
        ]
    ],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

matched_before_assignment = order_assignment[
    order_assignment["created_at_ist"]
    < order_assignment["assigned_at"]
].copy()

eligible_orders = order_assignment[
    order_assignment["created_at_ist"]
    >= order_assignment["assigned_at"]
].copy()

print("Matched night orders:", len(order_assignment))

print(
    "Orders before assignment excluded:",
    len(matched_before_assignment)
)

print(
    "Post-assignment night orders:",
    len(eligible_orders)
)

print(
    "Assigned customers without post-assignment night orders:",
    assignment["customer_id"].nunique()
    - eligible_orders["customer_id"].nunique()
)


# ============================================================
# 6. ORIGINAL RESULT RECONCILIATION
# ============================================================

print("\n3. ORIGINAL RESULT RECONCILIATION")
print("-" * 75)

all_night_orders = night.merge(
    assignment[
        ["customer_id", "experiment_group"]
    ],
    on="customer_id",
    how="inner"
)

original_counts = (
    all_night_orders.groupby("experiment_group")["order_id"]
    .nunique()
)

original_summary = pd.DataFrame({
    "assigned_users": group_sizes,
    "all_night_orders": original_counts
}).fillna(0)

original_summary["orders_per_user"] = (
    original_summary["all_night_orders"]
    / original_summary["assigned_users"]
)

print(original_summary.round(4).to_string())

original_control = original_summary.loc[
    "control", "orders_per_user"
]

original_treatment = original_summary.loc[
    "free_delivery", "orders_per_user"
]

original_lift = (
    (original_treatment / original_control - 1) * 100
)

print(
    "\nOriginal all-night-order lift:",
    round(original_lift, 2),
    "%"
)


# ============================================================
# 7. POST-ASSIGNMENT CUMULATIVE OUTCOME
# ============================================================

print("\n4. POST-ASSIGNMENT CUMULATIVE OUTCOME")
print("-" * 75)

post_counts = (
    eligible_orders.groupby("customer_id")["order_id"]
    .nunique()
    .rename("night_orders")
)

user_data = assignment[
    [
        "customer_id",
        "experiment_group",
        "assigned_at"
    ]
].merge(
    post_counts,
    on="customer_id",
    how="left"
)

user_data["night_orders"] = (
    user_data["night_orders"].fillna(0)
)

cumulative_summary = user_data.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders", "sum"),
    orders_per_assigned_user=("night_orders", "mean"),
    standard_deviation=("night_orders", "std")
)

print(cumulative_summary.round(4).to_string())

cumulative_control = user_data.loc[
    user_data["experiment_group"] == "control",
    "night_orders"
].to_numpy()

cumulative_treatment = user_data.loc[
    user_data["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

cumulative_control_mean = cumulative_control.mean()
cumulative_treatment_mean = cumulative_treatment.mean()

cumulative_lift = (
    (cumulative_treatment_mean / cumulative_control_mean - 1) * 100
)

print(
    "\nPost-assignment cumulative lift:",
    round(cumulative_lift, 2),
    "%"
)

print(
    "Note: This cumulative comparison may have unequal exposure "
    "if assignment dates differ."
)


# ============================================================
# 8. FIXED SEVEN-DAY EXPERIMENT OUTCOME
# ============================================================

print("\n5. FIXED SEVEN-DAY EXPERIMENT OUTCOME")
print("-" * 75)

FOLLOW_UP = pd.Timedelta(days=7)

# Include only customers with a complete seven-day
# observation period available in the dataset.

seven_day_users = assignment[
    assignment["assigned_at"] + FOLLOW_UP
    <= observation_end_exclusive
].copy()

print(
    "Customers with complete 7-day follow-up:",
    len(seven_day_users)
)

seven_day_orders = eligible_orders.merge(
    seven_day_users[
        ["customer_id", "assigned_at"]
    ],
    on=["customer_id", "assigned_at"],
    how="inner",
    validate="many_to_one"
)

seven_day_orders = seven_day_orders[
    seven_day_orders["created_at_ist"]
    < seven_day_orders["assigned_at"] + FOLLOW_UP
].copy()

seven_day_counts = (
    seven_day_orders.groupby("customer_id")["order_id"]
    .nunique()
    .rename("night_orders_7d")
)

seven_day_data = seven_day_users[
    [
        "customer_id",
        "experiment_group"
    ]
].merge(
    seven_day_counts,
    on="customer_id",
    how="left"
)

seven_day_data["night_orders_7d"] = (
    seven_day_data["night_orders_7d"].fillna(0)
)

seven_day_summary = seven_day_data.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders_7d", "sum"),
    mean_orders_per_user=("night_orders_7d", "mean"),
    standard_deviation=("night_orders_7d", "std")
)

print(seven_day_summary.round(5).to_string())

if set(seven_day_data["experiment_group"].unique()) != {
    "control",
    "free_delivery"
}:
    raise ValueError(
        "Both experiment groups need customers with full "
        "seven-day follow-up."
    )

control_7d = seven_day_data.loc[
    seven_day_data["experiment_group"] == "control",
    "night_orders_7d"
].to_numpy()

treatment_7d = seven_day_data.loc[
    seven_day_data["experiment_group"] == "free_delivery",
    "night_orders_7d"
].to_numpy()

control_mean_7d = control_7d.mean()
treatment_mean_7d = treatment_7d.mean()

difference_7d = treatment_mean_7d - control_mean_7d

lift_7d = (
    (treatment_mean_7d / control_mean_7d - 1) * 100
    if control_mean_7d > 0 else np.nan
)

print("\nControl 7-day orders/user:", round(control_mean_7d, 6))
print("Treatment 7-day orders/user:", round(treatment_mean_7d, 6))
print("Absolute difference:", round(difference_7d, 6))
print("Relative lift:", round(lift_7d, 2), "%")


# ============================================================
# 9. WELCH'S T-TEST
# ============================================================

print("\n6. SEVEN-DAY STATISTICAL SIGNIFICANCE")
print("-" * 75)

t_stat, p_value = stats.ttest_ind(
    treatment_7d,
    control_7d,
    equal_var=False
)

print("Welch t-statistic:", round(t_stat, 6))
print("Two-sided p-value:", p_value)

if p_value < 0.05:
    print("Statistically significant at 5%.")
else:
    print("Not statistically significant at 5%.")


# ============================================================
# 10. BOOTSTRAP CONFIDENCE INTERVAL
# ============================================================

print("\n7. SEVEN-DAY BOOTSTRAP CONFIDENCE INTERVAL")
print("-" * 75)

rng = np.random.default_rng(RANDOM_SEED)

bootstrap_differences = []
bootstrap_lifts = []

for _ in range(BOOTSTRAPS):

    sampled_control = rng.choice(
        control_7d,
        size=len(control_7d),
        replace=True
    )

    sampled_treatment = rng.choice(
        treatment_7d,
        size=len(treatment_7d),
        replace=True
    )

    c_mean = sampled_control.mean()
    t_mean = sampled_treatment.mean()

    bootstrap_differences.append(
        t_mean - c_mean
    )

    if c_mean > 0:
        bootstrap_lifts.append(
            (t_mean / c_mean - 1) * 100
        )

difference_ci = np.percentile(
    bootstrap_differences,
    [2.5, 97.5]
)

lift_ci = np.percentile(
    bootstrap_lifts,
    [2.5, 97.5]
)

print(
    "95% CI for absolute difference:",
    np.round(difference_ci, 6)
)

print(
    "95% CI for relative lift:",
    np.round(lift_ci, 2),
    "%"
)


# ============================================================
# 11. WEEKLY EXPERIMENT ANALYSIS
# ============================================================

print("\n8. WEEKLY EXPERIMENT PERFORMANCE")
print("-" * 75)

# Use complete exposure time for every assigned user.
# Each user's exposure in a week begins at the later of:
# assignment time or week start.

first_week = (
    observation_start.normalize()
    - pd.Timedelta(
        days=observation_start.weekday()
    )
)

last_week = (
    observation_end_exclusive.normalize()
    - pd.Timedelta(
        days=observation_end_exclusive.weekday()
    )
)

week_starts = pd.date_range(
    start=first_week,
    end=last_week,
    freq="7D"
)

weekly_results = []

for week_start in week_starts:

    week_end = min(
        week_start + pd.Timedelta(days=7),
        observation_end_exclusive
    )

    # Exposure starts at assignment or week start,
    # whichever is later.
    exposure_start = assignment["assigned_at"].where(
        assignment["assigned_at"] > week_start,
        week_start
    )

    exposure_end = week_end

    exposure_days = (
        exposure_end - exposure_start
    ).dt.total_seconds() / 86400

    exposure_days = exposure_days.clip(lower=0)

    week_orders = eligible_orders[
        (
            eligible_orders["created_at_ist"] >= week_start
        )
        &
        (
            eligible_orders["created_at_ist"] < week_end
        )
    ].copy()

    for group in ["control", "free_delivery"]:

        group_mask = (
            assignment["experiment_group"] == group
        )

        group_exposure_days = exposure_days[group_mask].sum()

        group_users = assignment.loc[
            group_mask & (exposure_days > 0),
            "customer_id"
        ]

        group_orders = week_orders[
            week_orders["experiment_group"] == group
        ]

        order_count = group_orders["order_id"].nunique()

        # Convert to orders per seven exposed user-days.
        rate = (
            order_count / group_exposure_days * 7
            if group_exposure_days > 0 else np.nan
        )

        weekly_results.append({
            "week_start": week_start.date(),
            "experiment_group": group,
            "exposed_users": group_users.nunique(),
            "exposed_user_days": group_exposure_days,
            "night_orders": order_count,
            "orders_per_7_user_days": rate
        })

weekly = pd.DataFrame(weekly_results)

weekly_pivot = weekly.pivot(
    index="week_start",
    columns="experiment_group",
    values="orders_per_7_user_days"
)

weekly_pivot["lift_pct"] = np.where(
    weekly_pivot["control"] > 0,
    (
        weekly_pivot["free_delivery"]
        / weekly_pivot["control"] - 1
    ) * 100,
    np.nan
)

print(weekly_pivot.round(4).to_string())


# ============================================================
# 12. NOVELTY TREND
# ============================================================

print("\n9. NOVELTY TREND")
print("-" * 75)

valid_lifts = weekly_pivot["lift_pct"].dropna()

if len(valid_lifts) >= 2:

    first_week_lift = valid_lifts.iloc[0]

    later_week_average = valid_lifts.iloc[1:].mean()

    print(
        "First observed week lift:",
        round(first_week_lift, 2),
        "%"
    )

    print(
        "Average subsequent weekly lift:",
        round(later_week_average, 2),
        "%"
    )

    print(
        "Change in lift:",
        round(later_week_average - first_week_lift, 2),
        "percentage points"
    )

    if first_week_lift > later_week_average:
        print(
            "The initial treatment effect is higher than "
            "the subsequent weekly average. This is consistent "
            "with a possible novelty effect."
        )
    else:
        print(
            "The initial treatment effect is not higher than "
            "the subsequent weekly average."
        )

else:
    print("Insufficient weekly observations.")

print(
    "\nCaution: Weekly trend is descriptive. "
    "It does not independently establish a novelty effect."
)


# ============================================================
# 13. SAVE ALL RESULTS
# ============================================================

assignment.to_csv(
    REPORTS / "experiment_assignments_verified.csv",
    index=False
)

user_data.to_csv(
    REPORTS / "experiment_post_assignment_user_results.csv",
    index=False
)

seven_day_data.to_csv(
    REPORTS / "experiment_7day_user_results.csv",
    index=False
)

cumulative_summary.to_csv(
    REPORTS / "experiment_cumulative_summary.csv"
)

seven_day_summary.to_csv(
    REPORTS / "experiment_7day_summary.csv"
)

weekly.to_csv(
    REPORTS / "experiment_weekly_results.csv",
    index=False
)

weekly_pivot.to_csv(
    REPORTS / "experiment_weekly_lift.csv"
)

# ============================================================
# 14. FINAL SUMMARY
# ============================================================

print("\n" + "=" * 75)
print("FINAL EXPERIMENT VERIFICATION SUMMARY")
print("=" * 75)

print("Original all-night-order lift:", round(original_lift, 2), "%")

print(
    "Post-assignment cumulative lift:",
    round(cumulative_lift, 2),
    "%"
)

print(
    "Seven-day treatment lift:",
    round(lift_7d, 2),
    "%"
)

print("Seven-day p-value:", p_value)

print(
    "Seven-day 95% lift CI:",
    np.round(lift_ci, 2),
    "%"
)

print("\nFILES SAVED:")

print("reports/experiment_assignments_verified.csv")
print("reports/experiment_post_assignment_user_results.csv")
print("reports/experiment_7day_user_results.csv")
print("reports/experiment_cumulative_summary.csv")
print("reports/experiment_7day_summary.csv")
print("reports/experiment_weekly_results.csv")
print("reports/experiment_weekly_lift.csv")

print("\nEXPERIMENT VERIFICATION COMPLETED")
print("=" * 75)