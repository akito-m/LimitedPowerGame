# Limited Power Game (LPG): replication package

**Manuscript version:** V33. **Package status:** v1.0 release candidate; not yet deposited in a public repository.

## 1. Overview

LPG is a stochastic agent-based competition model that separates asset ownership from deployment. Players enter with heterogeneous resource acquisition rates, automatically acquire the latest asset when affordable, deploy their strongest assets subject to a limit K, and exit probabilistically according to population-dependent competitive utility. The package supports numerical reproduction from archived simulation results and replay of the archived simulation conditions. It does not provide empirical validation against actual game-player data.

The three research questions concern competitive inequality (Figures 6–7), retention (Figure 8 and Tables 4–5), and cumulative purchases (Figures 9–10 and Table 5). Figure 11 and Table 6 address robustness. Purchases are a proxy for economic activity, not measured revenue or profit.

## 2. Installation and quick start

Extract the ZIP, open a terminal in the directory containing `reproduce.py`, and use Python 3.13 (tested previously with 3.13.5). A virtual environment is recommended.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell (instead of source): .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python reproduce.py --mode results
```

This regenerates 11 PDF figures and six tables (CSV and LaTeX fragments) without rerunning simulations. Outputs are written to `outputs/figures/` and `outputs/tables/`. Existing generated outputs may be replaced; archived input data are not modified. See `analysis/FIGURES.md` and `analysis/TABLES.md` for details and alternative output paths.

## 3. Package contents

| Path | Purpose |
|---|---|
| `data/` | Six principal archived datasets, one row per resource group per run |
| `originals/` | Original code, logs, plans, verification results, original V33 artwork (manuscript excluded) |
| `analysis/` | Reconstructed figure and table generation scripts |
| `outputs/` | Generated figures, tables and selected replay-check logs |
| `reproduce.py` | Common replay interface |
| `requirements.txt` | Direct dependency versions from the previous test environment |
| `manifest.csv` | Original inventory and SHA-256 hashes (not a manifest of every later addition) |
| `data_audit.csv` | Archived dataset counts and RMST completeness audit |
| `docs/data_dictionary.md` | Column definitions, units and aggregation rules |
| `docs/experiment_design.md` | Parameter grids, seed mapping and data reuse |

## 4. Replay simulation experiments

```sh
python reproduce.py --mode smoke
python reproduce.py --mode experiment2 --lam .01 --alpha 10 --k 20 --rep 0
python reproduce.py --mode experiment1 --limit 1
python reproduce.py --mode independent --g .005 --alpha .01 --k Unlimited --rep 0
```

Smoke mode runs one 40-turn case per series; these are not manuscript results. Full replay uses 1000 turns. Available series are `experiment1`, `experiment2`, `experiment3`, `experiment4`, `independent`, and `structural`. `--mode all` replays all six, including overlapping conditions, and can be computationally expensive. No reliable total runtime estimate has been established. `--limit N` limits runs per series. Filters select archived conditions, not arbitrary new settings; only filters corresponding to columns in a series are applied. Use `python reproduce.py --help` for options.

Replay results default to `replays/<series>/`; use `--output PATH` for a fresh destination. Existing per-run files are skipped without rechecking their contents. Full replay compares computed numerical columns with archived values using NumPy allclose (rtol 1e-9, atol 1e-8, equal_nan=True) and stops on a mismatch. Use a fresh directory for an independent check. The original Experiment 2 runner was not located; the wrapper reconstructs its execution from archived implementation labels and seed mapping.

## 5. Implementation verification

`python reproduce.py --mode verify` invokes the archived short comparison and individual-level verification scripts in temporary copies. It does not invoke every historical long-run check; see `originals/verification1/` and `originals/verification2/` for the original scripts and logs. The common verification mode passed the Step 6 end-to-end check. Historical scripts are preserved for provenance and may require path adaptation; prefer the common wrapper for routine replay.

## 6. Reproduction status and limitations

Previous package checks generated all 11 figures and six tables. Tables 4–6 matched the manuscript at displayed precision; selected figure values and all 25 Figure 11 purchase gains were checked. The plotting scripts reconstruct the artwork and do not guarantee identical PDF bytes or layout. Step 6 visually compared all 11 figures and checked selected numerical claims. Six smoke runs and two full Experiment 2 cases were checked previously (see `outputs/replay_checks/`). The entire simulation grid has not been replayed through the wrapper. Cross-platform compatibility and complete environment locking are not established. The package contains run-level group summaries, not individual player histories or all turn-level traces. See the reproduction report for the scope of the executed checks.

## 7. Citation and license

Please cite this package using CITATION.cff and the associated paper, “The Limited Power Game: Sustaining Both Strong and Weak Players through Asset Deployment Limits,” when available. No archival DOI or publication metadata has been assigned.

Code is MIT licensed; data, figures, tables, logs and documentation are CC BY 4.0 licensed. See LICENSE and LICENSES/. The manuscript is excluded. Third-party dependencies retain their own licenses. Copyright holder attribution should be confirmed before public deposit.

### Reproduction audit
See [reproduction report](docs/reproduction_report.md) and `outputs/verification/`. Run `python analysis/validate_results.py` to check the principal claims and selected published numerical values. All figures were visually compared; reconstructed artwork is not pixel-identical to V33. The full simulation sweep was not rerun.
