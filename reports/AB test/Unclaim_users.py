"""
A/B Test Simulation — Activation Rate for Unclaimed Sessions
EV Charging Product Analytics Project

Context: this experiment was never actually run. The underlying
dataset (ACN-Data) is historical with no push-notification feature,
so there is no real "before/after" result to analyze. Instead, this
script simulates what a real experiment's results WOULD look like,
assuming the hypothesized effect is true — demonstrating the full
A/B testing workflow (power analysis -> simulation -> significance
test -> interpretation) end to end.

Baseline numbers below come from the project's funnel analysis
(see sql/03_funnel.sql): out of 25,975 sessions, 25,226 were
claimed (userID present), giving a 97.12% identification rate.
The legacy activation label is retained below as an identification proxy.
"""

import numpy as np
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest

# fixes the random numbers so results are reproducible on every run
np.random.seed(42)

# ============================================================
# Step 1: Power analysis — how many users do we need per group?
# ============================================================

baseline_rate = 25226 / 25975  # SQL session identification rate (control)
target_rate = baseline_rate + (1 - baseline_rate) / 2  # hypothetical intervention
                          # (cuts the remaining unclaimed share in half)
alpha = 0.05              # accept a 5% chance of a false positive
power = 0.8               # want an 80% chance of detecting the effect
                          # if it's actually real

# proportion_effectsize converts two raw percentages into a single
# standardized "effect size" number (Cohen's h) — this is the input
# format the power-solving function actually needs, since a 1-point
# move near 50% and a 1-point move near 97% aren't statistically
# "the same size" of change.
effect_size = proportion_effectsize(target_rate, baseline_rate)

sample_size = NormalIndPower().solve_power(
    effect_size=effect_size,
    alpha=alpha,
    power=power,
    ratio=1.0,               # equal-sized control and treatment groups
    alternative='two-sided'  # we only care whether there's a difference,
                              # not which direction it goes in
)
sample_size = int(np.ceil(sample_size))

print(f"Baseline activation rate: {baseline_rate*100:.2f}%")
print(f"Target activation rate:   {target_rate*100:.2f}%")
print(f"Effect size (Cohen's h):  {effect_size:.4f}")
print(f"Required sample size per group: {sample_size}")
print(f"Total sample size (both groups): {sample_size*2}\n")

# ============================================================
# Step 2: Simulate the experiment
# ============================================================

# np.random.binomial(n=1, p=..., size=...) flips a weighted coin once
# per simulated user, landing "activated" with probability p.
group_a = np.random.binomial(n=1, p=baseline_rate, size=sample_size)  # control
group_b = np.random.binomial(n=1, p=target_rate, size=sample_size)    # treatment

group_a_activated = group_a.sum()
group_b_activated = group_b.sum()

print(f"Group A (control):   {group_a_activated}/{sample_size} activated "
      f"({100*group_a_activated/sample_size:.2f}%)")
print(f"Group B (treatment): {group_b_activated}/{sample_size} activated "
      f"({100*group_b_activated/sample_size:.2f}%)\n")

# ============================================================
# Step 3: Run the significance test
# ============================================================

counts = [group_b_activated, group_a_activated]  # successes per group
nobs = [sample_size, sample_size]                # trials per group

z_stat, p_value = proportions_ztest(counts, nobs, alternative='two-sided')

print(f"Z-statistic: {z_stat:.3f}")
print(f"P-value:     {p_value:.4f}\n")

# ============================================================
# Step 4: Interpret the result
# ============================================================

if p_value < alpha:
    print(f"Result: statistically significant (p < {alpha}).")
    print("The observed lift is unlikely to be due to chance alone.")
else:
    print(f"Result: NOT statistically significant (p >= {alpha}).")
    print("Cannot rule out that the observed difference is just noise.")

print("Simulation only: the target halves the SQL baseline's unclaimed share.")
print("Repeated sessions from the same user are not independent experimental users.")
print("This simulated p-value does not establish a real intervention effect.")
