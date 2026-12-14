# Data dictionary

All six CSVs in `data/` contain five rows per run (tiers 1–5, highest to lowest resource rate). Counts are integers, rates/probabilities are dimensionless, durations are in turns. `Unlimited` is a literal string, not a missing value. Replication numbers are zero-based. See `experiment_design.md` for implicit fixed parameters.

| Column | Definition |
|---|---|
| tier | Resource group, 1–5 |
| entrants | Number entering this group over the entire run |
| person_turns | Sum of pre-exit group population over turns; entry and exit turns included |
| purchases | Total assets purchased, including initial purchases |
| repeat_purchases | Purchases minus entrants |
| mean_observed_duration | Person-turns divided by entrants (includes right-censored observations; not RMST) |
| rmst | Restricted mean survival time: person-turns during first 500 ages of entrants in turns 1–500, divided by number of those entrants; entry age is 1 |
| entry_exit_probability | Mean modeled exit probability on entry, weighted by entrant counts; not observed exit fraction |
| second_purchase_fraction | Fraction of entrants who make a second purchase within the observation period |
| final_survivors | Number remaining after exits on final turn |
| g | Per-turn geometric power growth rate |
| alpha | Positive utility scale in exit probability function |
| rep | Zero-based replication index |
| K | Positive integer deployment limit or literal Unlimited |
| d | Geometric ratio of entry weights across consecutive tiers |
| lam | Maximum exit probability parameter (lambda) |
| profile | Resource-rate profile A, B or C |
| E | Number of entrants per turn |
| implementation | Archived implementation label (case-insensitive; NumPy/original or Numba) |
| late_population | Mean pre-exit group population over turns 901–1000 |
| late_power | Mean of per-turn group mean power normalized by latest asset power, over turns 901–1000; empty-group turns excluded |
| late_gini | Mean population-wide power Gini coefficient over turns 901–1000; repeated across five rows |
| late_max_power | Mean population-wide maximum normalized power over turns 901–1000; repeated across five rows |
| survival_2 | Fraction of first-half entrants present before exits at age 2 |
| survival_5 | Same at age 5 |
| survival_10 | Same at age 10 |
| survival_50 | Same at age 50 |
| survival_100 | Same at age 100 |
| function | Exit function name: logistic or arctangent in structural.csv |
| gini | Structural dataset population-wide mean Gini over turns 901–1000, repeated across tiers |

RMST and survival are undefined if no eligible first-half entrant exists (NaN); no RMST is missing in the six archived datasets. Group mean power is undefined in an empty group. Do not interpret missing fields as zero. Independent runs do not record Gini; the rational Gini comparison in Table 6 is unavailable.

## Aggregation

Sum purchases across tiers within each run before averaging across replications. Average RMST separately for each tier. Deduplicate population-wide metrics by run before averaging; never sum the five repeated Gini or maximum-power values. Joint improvement requires strictly higher mean purchases and strictly higher mean RMST for every tier relative to Unlimited. Purchase gain (%) = 100 × (limited mean / unlimited mean − 1). Best K is selected among examined finite candidates, not a continuous optimum. Independent tests hold the original selected K fixed. See `analysis/TABLES.md` for details.

## Exact dataset schemas

- `experiment1.csv`: `tier`, `entrants`, `person_turns`, `purchases`, `repeat_purchases`, `mean_observed_duration`, `rmst`, `entry_exit_probability`, `second_purchase_fraction`, `final_survivors`, `g`, `alpha`, `rep`, `K`, `d`, `lam`, `late_population`, `late_power`, `late_gini`, `late_max_power`, `survival_2`, `survival_5`, `survival_10`, `survival_50`, `survival_100`

- `experiment2.csv`: `tier`, `entrants`, `person_turns`, `purchases`, `repeat_purchases`, `mean_observed_duration`, `rmst`, `entry_exit_probability`, `second_purchase_fraction`, `final_survivors`, `g`, `alpha`, `rep`, `K`, `d`, `lam`, `late_population`, `late_power`, `late_gini`, `late_max_power`, `survival_2`, `survival_5`, `survival_10`, `survival_50`, `survival_100`, `implementation`

- `experiment3.csv`: `tier`, `entrants`, `person_turns`, `purchases`, `repeat_purchases`, `mean_observed_duration`, `rmst`, `entry_exit_probability`, `second_purchase_fraction`, `final_survivors`, `g`, `alpha`, `rep`, `K`, `d`, `lam`, `profile`, `implementation`, `late_population`, `late_power`, `late_gini`, `late_max_power`, `survival_2`, `survival_5`, `survival_10`, `survival_50`, `survival_100`

- `experiment4.csv`: `tier`, `entrants`, `person_turns`, `purchases`, `repeat_purchases`, `mean_observed_duration`, `rmst`, `entry_exit_probability`, `second_purchase_fraction`, `final_survivors`, `g`, `alpha`, `rep`, `K`, `d`, `lam`, `profile`, `E`, `implementation`, `late_population`, `late_power`, `late_gini`, `late_max_power`, `survival_2`, `survival_5`, `survival_10`, `survival_50`, `survival_100`

- `independent.csv`: `tier`, `entrants`, `person_turns`, `purchases`, `repeat_purchases`, `mean_observed_duration`, `rmst`, `entry_exit_probability`, `second_purchase_fraction`, `final_survivors`, `g`, `alpha`, `K`, `rep`

- `structural.csv`: `tier`, `entrants`, `person_turns`, `purchases`, `repeat_purchases`, `mean_observed_duration`, `rmst`, `entry_exit_probability`, `second_purchase_fraction`, `final_survivors`, `function`, `g`, `alpha`, `K`, `rep`, `gini`
