# Table reproduction (V33)

Run `python analysis/generate_tables.py` with pandas and numpy installed. Outputs are written to `outputs/tables/` (override with `--out`). CSV and LaTeX tabular fragments are generated for all six tables. Fragments are intended for numerical reproduction, not identical typesetting; they require booktabs. Tables 1–3 combine fixed design settings transcribed from V33 with observed candidate values and calculated entry shares. Tables 4–6 are calculated from archived per-run data. The script asserts that every displayed numerical result in Tables 4–6 agrees with V33 after rounding.

Table 5: sum purchases across five tiers within each replication, then average across three replications. Average RMST separately by tier. Joint improvement requires strictly positive differences for all six metrics relative to unlimited deployment. Select the finite candidate with the highest mean purchases (smallest K if exactly tied). The details CSVs list each parameter combination, gain, best K and all jointly improving limits. Experiments overlap; do not pool their counts as independent observations.

Table 6: use the previously selected best K from the archived plan, and compare against unlimited deployment using three replications per function. Rational observations are reused from independent.csv (rep < 3); logistic and arctangent observations are from structural.csv. Rational Gini is not recorded in that dataset, so it is reported as unavailable rather than zero. Details CSV includes each of the 27 function/parameter combinations.

No simulation is rerun. Original files are unchanged. The archived manifest covers the original inventory, not new scripts or outputs. The generated fragments do not replace the manuscript tables automatically.
