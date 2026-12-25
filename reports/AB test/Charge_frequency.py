"""
A/B Test Simulation — Charging Frequency Lift for Activated Users
EV Charging Product Analytics Project

Context: this experiment was never actually run. This script walks
through the full power-analysis -> feasibility check -> simulation ->
t-test workflow for a CONTINUOUS outcome (charging session count per
user), which needs different tools than direction 1 and direction 3
(both used proportions / z-tests, because "activated" and "returned"
are yes/no outcomes -- "how many times someone charged" is not).

Baseline numbers come from all 458 identified users in the funnel:
mean session count = 55.08, std = 70.99 -- extremely right-skewed
(std > mean), meaning a small number of "power users" charge far
more often than the typical user, and that noise is what makes this
metric hard to move a statistical needle on.
"""

import numpy as np
from scipy import stats
from statsmodels.stats.power import TTestIndPower

np.random.seed(42)

# Source: data/processed/customer_sessions_count.csv, checked against SQL.
baseline_mean = 55.07860262008734
baseline_std  = 70.99010887902443
n_users       = 458
n_per_group   = n_users // 2   # 229 -- splitting the entire identified population

alpha = 0.05
power = 0.8

# ============================================================
# PART 1: Naive business ask -- "can we lift frequency by 10%?"
# ============================================================
print("=" * 60)
print("PART 1: Target = +10% lift")
print("=" * 60)

target_mean_10 = baseline_mean * 1.10
diff_10 = target_mean_10 - baseline_mean
d_10 = diff_10 / baseline_std   # Cohen's d: assumes equal variance in both groups

required_n_10 = TTestIndPower().solve_power(
    effect_size=d_10, alpha=alpha, power=power, ratio=1.0, alternative='two-sided'
)
required_n_10 = int(np.ceil(required_n_10))

print(f"Baseline mean: {baseline_mean:.2f} sessions")
print(f"Target mean (+10%): {target_mean_10:.2f} sessions")
print(f"Cohen's d: {d_10:.4f}")
print(f"Required n per group: {required_n_10}  (total: {required_n_10*2})")
print(f"Actual activated users available: {n_users}")
feasible_10 = required_n_10 * 2 <= n_users
print(f"Feasible? {'YES' if feasible_10 else 'NO'} "
      f"-- short by {required_n_10*2 - n_users} people\n")

# ============================================================
# PART 2: What's the actual ceiling? (MDE with all 458 users)
# ============================================================
print("=" * 60)
print(f"PART 2: Minimum Detectable Effect with all {n_users} users")
print("=" * 60)

mde_d = TTestIndPower().solve_power(
    effect_size=None, nobs1=n_per_group, alpha=alpha, power=power,
    ratio=1.0, alternative='two-sided'
)
mde_diff = mde_d * baseline_std
mde_pct = mde_diff / baseline_mean * 100

print(f"With {n_per_group} per group, minimum detectable Cohen's d: {mde_d:.4f}")
print(f"-> minimum detectable lift: {mde_diff:.2f} sessions ({mde_pct:.1f}%)")
print(f"CONCLUSION: a real experiment on this population needs a TRUE lift")
print(f"of at least ~{mde_pct:.0f}% to have an 80% chance of ever being detected.")
print(f"The 10% target from Part 1 is well below this floor -- not testable here.\n")

# ============================================================
# PART 3: A feasible target -- +35% lift (compare with the MDE above)
# ============================================================
print("=" * 60)
print("PART 3: Target = +35% lift")
print("=" * 60)

target_mean_35 = baseline_mean * 1.35
diff_35 = target_mean_35 - baseline_mean
d_35 = diff_35 / baseline_std

required_n_35 = TTestIndPower().solve_power(
    effect_size=d_35, alpha=alpha, power=power, ratio=1.0, alternative='two-sided'
)
required_n_35 = int(np.ceil(required_n_35))

print(f"Target mean (+35%): {target_mean_35:.2f} sessions")
print(f"Cohen's d: {d_35:.4f}")
print(f"Required n per group: {required_n_35}  (total: {required_n_35*2})")
print(f"Actual activated users available: {n_users}")
feasible_35 = required_n_35 * 2 <= n_users
print(f"Feasible? {'YES' if feasible_35 else 'NO'}\n")

# ---- Simulate the experiment ----
# Real session counts are non-negative and heavily right-skewed; a normal
# distribution is a simplification (same spirit as the binomial
# simplification used in the proportions tests), so negative draws are
# clipped to 0 to keep the simulated data physically possible.
group_a = np.random.normal(loc=baseline_mean, scale=baseline_std, size=n_per_group)
group_b = np.random.normal(loc=target_mean_35, scale=baseline_std, size=n_per_group)
group_a = np.clip(group_a, 0, None)
group_b = np.clip(group_b, 0, None)

print(f"Simulated control mean:   {group_a.mean():.2f}  (n={n_per_group})")
print(f"Simulated treatment mean: {group_b.mean():.2f}  (n={n_per_group})")

# ---- Run the significance test ----
t_stat, p_value = stats.ttest_ind(group_b, group_a, equal_var=True, alternative='two-sided')

print(f"\nT-statistic: {t_stat:.3f}")
print(f"P-value:     {p_value:.4f}")

if p_value < alpha:
    print(f"Result: statistically significant (p < {alpha}).")
    print("The observed lift is unlikely to be due to chance alone.")
else:
    print(f"Result: NOT statistically significant (p >= {alpha}).")
    print("Cannot rule out that the observed difference is just noise.")

print("""
Reminder: the p-value tests the difference IN THIS SIMULATED DATASET.
The underlying normal treatment mean was assumed to be 35% higher.
Clipping negative draws to zero changes both simulated means, so the
realized relative lift is not necessarily 35%. The power calculation
uses the original, unclipped mean and standard deviation assumptions.
This does not establish the effect of a real loyalty/reminder program.
""")
