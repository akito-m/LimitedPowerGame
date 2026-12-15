LPG V74 implementation verification
Run: python verify.py (216 short coupled comparisons).
Dependencies: Python, numpy, pandas, numba.
core.py and beta.py are unmodified copies of LPG_AD/lpg.py and LPG_beta_full/lpg.py.
The oracle uses individual ledgers, absolute card powers, direct pairwise utility, and individual Bernoulli exits. Exit counts are injected into the production simulation; this tests probabilities and state transitions, not the production random sampler itself. Revenue is checked against the experiment runner's paid-turn formula. Model D legacy repeat_purchases and second_purchase_fraction are not validated or used as research outcomes. No empirical validation is claimed.
long_checks.csv: eight additional 200-turn comparisons using verify.verify with T=200,E=8, seed=42, g=.01, rational function, models A/D, K=5/None, beta=0/1.
beta_zero_checks.csv: exact comparison of all three returned frames for core and beta at beta=0, T=200,E=100, entry seed 123, exit seed 456, g=.01, lambda=.1, alpha=100, models A/D, K=1/5/None.
