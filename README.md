# Limited Power Game — replication package v2.0

Akito Monden, *The Limited Power Game: Why Restricting Asset Deployment Can Increase Game Revenue* (manuscript V85). The manuscript is not included.

## Quick start

Use Python 3.13. Create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
python run_all.py quick --out results-quick
python run_all.py analysis --out results-analysis
```

Use a new output directory for each run. `quick` runs small smoke tests; `analysis` uses archived simulation outputs to regenerate ten manuscript figures and selected table data. See [figure and table map](docs/FIGURE_TABLE_MAP.md).

## Rerunning simulations

```sh
python run_all.py verify --out results-verification
python run_all.py full --out ../results-full --max-stages 1
python run_all.py full --out ../results-full --resume
```

Full mode is expensive. Omit `--max-stages` to run all remaining stages. Use one process per output directory, outside the package. Resume checks the source manifest and selected completed outputs; do not modify them. Failed stages are rerun. Full mode excludes archived experiment CSVs and PDFs except two comparison oracles. Full and verify modes have not been tested end-to-end. See [validation and limitations](docs/VALIDATION.md).

## Experiment map

| Manuscript section | Directory | Entry point |
|---|---|---|
| 5.1–5.4, Main model | LPG_AD | run.py LAMBDA G (nine parameter pairs; internal identifier `A`) |
| 5.6, Alternative entry model | LPG_AD | same runner (internal identifier `D`) |
| 5.2, Gini and power | LPG_RQ1_analysis | rq1_analysis.py; make_rq1_figure.py |
| 5.3, population | LPG_population | run.py |
| 5.3, age-specific retention | LPG_age_analysis | age_analysis.py (requires population summary.csv) |
| 5.4, independent replication | LPG_independent_B | run.py; aggregate.py |
| 5.5, long horizon | LPG_long | run.py |
| 5.6, entrant distribution | LPG_d_pilot; LPG_robustness | original runners; analysis/aggregate_robustness.py |
| 5.6, population dependence | LPG_beta; LPG_beta_full | run.py; LPG_beta_full/aggregate.py |
| 5.6, exit functions | LPG_robustness | run.py and run_batch2.py–run_batch12.py |
| 5.6, extended sensitivity | LPG_g_lambda_pilot | run.py |
| 5.7, empirical comparison | LPG_empirical | run.py (requires long-horizon data) |
| 5.1, verification | LPG_verification; LPG_verification_extra | verify.py; verify_metrics.py; neutral.py |

LPG_calibrated_K contains supplementary rational-exit experiments used in robustness aggregation; it is not a calibration of the manuscript model. Some original runners include additional exploratory settings. Do not interpret all archived columns or runs as reported outcomes.

## Revenue and retention

For the main model, revenue for a spending group equals its spending rate multiplied by (person-turns minus entrants); for the alternative entry model, payment begins at entry and revenue equals spending rate multiplied by person-turns. The internal identifiers `A` and `D` and directory `LPG_AD` are retained solely for compatibility with archived scripts and CSV files. Historical purchase-based fields are retained for provenance; the alternative entry model's legacy repeat_purchases and second_purchase_fraction are not validated outcomes. RMST uses the manuscript's specified entry cohorts and observation horizon. The original seeds and parameters are embedded in the experiment runners.

## License and citation

See LICENSE and LICENSES/. Suggested citation: Akito Monden (2026), *The Limited Power Game: Replication Package*, version 2.0 [software and data]. Cite the associated manuscript separately. No DOI has been assigned. Licensing is subject to author confirmation before public distribution. The empirical survival estimates are approximate readings of Periáñez et al.'s published survival curves, not original player records.

## Package contents

- `LPG_*`: experiment code and archived results (including exploratory settings).
- `analysis/`: figure generation, aggregation and comparison scripts.
- `reference/`, `figures/`: manuscript reference data and original figures.
- `checks/`: concise numerical and figure comparison records.
- `docs/`: figure/table map and validation scope.
- `SHA256SUMS`: file integrity manifest (on Unix: `sha256sum -c SHA256SUMS`).

To repeat numerical claim checks: `python analysis/audit_manuscript.py` and `python analysis/audit_remaining.py`. These overwrite their respective check CSVs; use a disposable copy if preserving the manifest. Optional figure comparison requires PyMuPDF.
