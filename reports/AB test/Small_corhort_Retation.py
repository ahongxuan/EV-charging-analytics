"""
A/B Test Feasibility Check — Small-Cohort Recall Intervention
EV Charging Product Analytics Project

Context: cohort 2019-02-11 started with 11 users. By week 20, only
1 of them (9.09%) was still returning. This script asks: could we
validate a "recall push notification" with an A/B test on THIS
specific cohort, the way we did for the unclaimed-session push
(direction 1)?

Unlike direction 1, the teaching point here isn't a new tool --
it's what happens when you plug real numbers into the SAME tool
and the answer comes back "you don't have enough people."
"""

import numpy as np
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize, proportions_ztest

np.random.seed(42)

# ============================================================
# Step 1: Power analysis -- how many people would we need?
# ============================================================

cohort_size = 11          # SQL: cohort 2019-02-11 has 11 users at week 0
baseline_rate = 1 / 11    # SQL: 1 returning user at week 20; use exact counts
target_rate = 0.40        # hoped-for rate if a recall push works
                           # (a hypothetical target, not a measured push effect)
alpha = 0.05
power = 0.8

effect_size = proportion_effectsize(target_rate, baseline_rate)

required_n = NormalIndPower().solve_power(
    effect_size=effect_size,
    alpha=alpha,
    power=power,
    ratio=1.0,
    alternative='two-sided'
)
required_n = int(np.ceil(required_n))

print("=" * 60)
print("STEP 1: How many people would this test need?")
print("=" * 60)
print(f"Baseline return rate: {baseline_rate*100:.2f}%")
print(f"Target return rate:   {target_rate*100:.2f}%")
print(f"MDE (gap we're trying to detect): {(target_rate-baseline_rate)*100:.1f} percentage points")
print(f"Effect size (Cohen's h): {effect_size:.4f}  <- huge, because the gap is huge")
print(f"\nRequired sample size PER GROUP: {required_n}")
print(f"Required TOTAL (both groups):   {required_n*2}")
print(f"\nActual people who exist in this cohort: {cohort_size}")
feasible = required_n * 2 <= cohort_size
print(f"Feasible as a real A/B test? {'YES' if feasible else 'NO'}")
if not feasible:
    print(f"  -> short by {required_n*2 - cohort_size} people "
          f"({(required_n*2)/cohort_size:.1f}x more than actually exist)")

# ============================================================
# Step 2: What if we ran it anyway, on all 11 people we have?
# ============================================================
# This is the honest version of "just ship it and see" -- split the
# 11 real people into two small groups and simulate what a recall
# push MIGHT do, so we can see just how unreliable the readout is
# at this scale.

print("\n" + "=" * 60)
print("STEP 2: What happens if we run it anyway, on the 11 people we have?")
print("=" * 60)

n_control = cohort_size // 2       # 5
n_treatment = cohort_size - n_control  # 6

group_a = np.random.binomial(n=1, p=baseline_rate, size=n_control)      # control, no push
group_b = np.random.binomial(n=1, p=target_rate, size=n_treatment)      # treatment, gets push

a_returned = group_a.sum()
b_returned = group_b.sum()

print(f"Control (n={n_control}, no push):      {a_returned}/{n_control} returned "
      f"({100*a_returned/n_control:.1f}%)")
print(f"Treatment (n={n_treatment}, gets push): {b_returned}/{n_treatment} returned "
      f"({100*b_returned/n_treatment:.1f}%)")

counts = [b_returned, a_returned]
nobs = [n_treatment, n_control]
z_stat, p_value = proportions_ztest(counts, nobs, alternative='two-sided')

print(f"\nZ-statistic: {z_stat:.3f}")
print(f"P-value:     {p_value:.4f}")

if p_value < alpha:
    print(f"Result: 'significant' at p < {alpha} -- but see the caveat below.")
else:
    print(f"Result: NOT significant (p >= {alpha}).")

print("""
Caveat: with only 5 vs 6 people, a single person's outcome swings the
observed rate by ~17-20 percentage points. Power is low, and the normal
approximation used by this z-test is unreliable at these small counts.
This simulated readout is exploratory and does not validate a real push.
""")

# ============================================================
# Step 3: Repeat the tiny experiment many times to show the noise
# ============================================================
# One run of 5-vs-6 could get lucky or unlucky. Let's rerun the same
# simulated experiment 1000 times and see how often it comes back
# "significant" purely from sampling noise, even though the true
# effect is fixed.

print("=" * 60)
print("STEP 3: How consistent is that result? (1,000 repeated simulations)")
print("=" * 60)

np.random.seed(42)
n_sims = 1000
significant_count = 0
undefined_count = 0

for _ in range(n_sims):
    a = np.random.binomial(n=1, p=baseline_rate, size=n_control)
    b = np.random.binomial(n=1, p=target_rate, size=n_treatment)
    try:
        # Both arms can have zero events, yielding an undefined z statistic.
        with np.errstate(divide='ignore', invalid='ignore'):
            _, p = proportions_ztest([b.sum(), a.sum()], [n_treatment, n_control],
                                       alternative='two-sided')
        if not np.isfinite(p):
            undefined_count += 1
            continue
        if p < alpha:
            significant_count += 1
    except Exception:
        undefined_count += 1

observed_power = significant_count / n_sims
print(f"Out of {n_sims} simulated runs of this exact test (assuming the effect")
print(f"is REALLY there at 9.09% -> 40%), only {observed_power*100:.1f}% came back significant.")
print(f"This estimates the rejection frequency at n={n_control} vs {n_treatment};")
print("it is a Monte Carlo estimate for this approximate test, not exact power.")
print(f"Undefined tests: {undefined_count}/{n_sims}; counted as non-rejections.")
print("The result is below the 80% target and does not validate a real intervention.")
