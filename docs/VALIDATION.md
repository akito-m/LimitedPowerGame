# Validation and limitations

Prior release-candidate checks recorded 5,830 simulation reruns (including overlapping conditions), 156 manuscript claim checks with no mismatches, regeneration of all ten figures, and exact rendered pixel agreement at 72 dpi for the six experimental figures. Four reconstructed theory figures differ in layout. All seven tables were reviewed, not every cell independently audited. Selected comparison records are retained in `checks/`. Detailed development logs are not included.

Quick and analysis modes passed in the pinned host environment. All verify components passed individually. Full-mode checkpoints were tested through 11 of 36 stages; a subsequent mixed-input integration test used regenerated age outputs and archived sensitivity data. Full/verify end-to-end execution, forced termination recovery and clean dependency installation remain unverified. Some derived data lack a complete automated reconstruction path. Empirical estimates are approximate readings of published curves, not independently digitized or validated here.

The legacy `LPG_d_pilot/summary.csv` gain column does not reproduce Table 5. Recompute paid revenue from `combined.csv` as (person_turns - entrants) times spending rate. Original data are retained for provenance. `LPG_calibrated_K` includes supplementary rational-exit results consumed by robustness aggregation, not calibration of the manuscript model.

The existing MIT and CC BY 4.0 licensing policy is retained, pending author confirmation before public release.
