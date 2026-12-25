# Updated A/B Simulation Outputs

These files contain console output from the existing scripts after updating their baseline constants to match the current SQL data. They are simulated outcomes, not real experiment results. The original file paths, step/part structure, seed 42, target assumptions, and statistical procedures are retained. Undefined small-sample z-tests are counted explicitly as non-rejections.

| Output | Script |
| --- | --- |
| [Charge_frequency.txt](Charge_frequency.txt) | [Charge_frequency.py](../Charge_frequency.py) |
| [Small_corhort_Retation.txt](Small_corhort_Retation.txt) | [Small_corhort_Retation.py](../Small_corhort_Retation.py) |
| [Unclaim_users.txt](Unclaim_users.txt) | [Unclaim_users.py](../Unclaim_users.py) |

[environment.json](environment.json) records the Python and package versions used. The root `requirements.txt` pins the numerical libraries to those tested versions. The exact Python patch version is recorded for provenance, not required by the scripts.

Sources: [funnel summary](../../../data/processed/funnel_summary.csv), [user session summary](../../../data/processed/customer_sessions_count.csv), and [cohort counts](../../../data/processed/cohort_with_users.csv).

The session-identification target is 98.5582%, computed by halving the remaining unidentified share from 25,226 / 25,975. The frequency baseline is 458 users, mean 55.07860262008734, and sample SD 70.99010887902443. The recall baseline is exactly 1 / 11 in week 20 of the February 11, 2019 cohort.

The small-cohort z-test is approximate and unreliable at such small counts. The clipped-normal frequency simulation changes generated means relative to the power assumptions. No simulated p-value demonstrates a real intervention effect.
