Population dependence sensitivity pilot, LPG V72.
Run: python run.py (Python, numpy, pandas, numba).
275 runs, reference setting, beta=0,.25,.5,.75,1; 11 K; 5 replicates.
Baseline comparison expects ../LPG_AD/batch_0.1_0.01.csv.
N0=2000; scaling ((N0-1)/(N-1))**beta, with denominator guarded at 1.
summary.csv contains five group rows per run. S4 is survival at age 5 (elapsed 4); S20 and S100 are participation ages 20 and 100.
Same seed schedule as main experiment, not independent replication.
