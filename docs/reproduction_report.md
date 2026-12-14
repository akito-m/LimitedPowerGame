# Reproduction audit — manuscript V33 (Step 6)

## Executed checks
- `python reproduce.py --mode results`: generated all 11 PDFs and six CSV/LaTeX tables; numerical assertions for Tables 4–6 passed. Tables 1–3 were manually compared with the manuscript design settings and agree in content.
- `python analysis/validate_results.py`: recomputed the original best limits and independent paired differences from per-run data. 20/25 original combinations jointly improve at the best limit; all 20 reproduce joint improvement at that fixed limit, including all ten matched comparisons per combination. All six individual one-sided 95% paired t lower bounds are positive in these 20 combinations. All 25 purchase gains and their lower bounds are positive; gains range from 6.1296358501 to 531.0632414080 percent. No multiplicity adjustment. Selected numerical claims in Figures 6–10 also passed.
- `python reproduce.py --mode verify`: 132/132 short comparisons agree in counts and floating-point metrics; 99,000 inventory states and 300 utility checks passed; 72 individual-based comparisons passed (maximum probability error 3.7144e-14). These are new executions of archived verification scripts.
- SHA-256 checks passed for all 73 original/data manifest entries. Manuscript source and 11 original figures match the V33 archive byte for byte.

## Figure audit
All eleven regenerated PDFs were rendered and visually compared side by side with V33. The following checks establish semantic agreement, not pixel or vector identity.

| Figure | Checked content | Remaining differences |
|---|---|---|
| 1 | Card values, acquisition turns, powers and ratios | Card arrangement, shading, arrows |
| 2 | Increasing pairwise utility, population example U=30, normalized exit curve | Annotation positions and grid |
| 3 | Four theoretical curves, K=5 and unlimited, g=.05 and .1 | Vertical axis range and line colors |
| 4 | Four marginal-benefit curves, age 1–50 | Line styles and grid |
| 5 | Four compensation curves, log axis and multiplier range | Line styles |
| 6 | Five observed series and theoretical bounds, all K labels | Grid and styling |
| 7 | Five Gini series, all K labels | Grid and styling |
| 8 | Five RMST series, reference condition | Axis ticks and legend |
| 9 | Five purchase series, units and error bars | Grid and styling |
| 10 | Two purchase series, five groups, units and error bars | Legend and styling |
| 11 | 25 fixed-limit gains and three normalized exit functions | Line styles and grid |

The original PDFs are retained for publication. Regenerated figures are analytical reconstructions. Original plotted coordinates were not extracted exhaustively from PDF vector paths; full point-by-point equality with original artwork is not certified.

## Scope and limitations
No new full 1000-turn experiment sweep was performed in this step. The five archived long verification runs were not rerun. No LaTeX compilation or cross-platform testing was performed. The checks do not establish empirical validity or reoptimized limits. The v1.0 package adds license and citation metadata; the archival DOI remains pending. The manuscript was removed for release, while its original figures were retained.

Logs and independent per-condition audit CSV are under `outputs/verification/`.
