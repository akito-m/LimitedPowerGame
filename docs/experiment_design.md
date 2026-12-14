# Experiment design and provenance

All manuscript simulations use 1000 turns, five tiers and K in {1,2,3,4,5,6,8,10,20,50,Unlimited} (selected subsets for follow-up experiments). Default fixed settings: profile C, d=3, E=100, lambda=.1, g=.05, alpha=1 unless varied below. Entry weights are proportional to d^(tier−1). Resource rates are A=(1,.5,.25,.125,.0625), B=(1,.8,.4,.2,.1), C=(1,.8,.6,.4,.2).

| Dataset | Varied parameters | Runs | Replications |
|---|---|---:|---:|
| experiment1.csv | g=.005,.01,.02,.05,.1; alpha=.01,.1,1,10,100 | 825 | 3 |
| experiment2.csv | lambda=.01,.05,.1,.2; alpha=.01,.1,1,10,100 | 660 | 3 |
| experiment3.csv | profile A/B/C; d=1.5,2,3,4 | 396 | 3 |
| experiment4.csv | E=10,50,100,200; alpha=.01,.1,1,10,100 | 660 | 3 |
| independent.csv | Experiment 1 g/alpha grid; fixed best and selected joint K, plus Unlimited | 510 | 10 |
| structural.csv | g=.005,.05,.1; alpha=.01,1,100; logistic/arctangent; selected K plus Unlimited | 114 | 3 |

Experiment 1–4 use the rational exit function. Experiments 2, 3 and 4 reuse 165, 33 and 165 runs from Experiment 1 respectively. The structural comparison reuses the first three independent rational replications; structural.csv contains only newly executed alternative-function runs. The 3165 archived run records are not all independent. Independent and structural plans are preserved in `originals/independent/plan.csv` and `originals/structural/plan.csv`. The structural comparison in Table 6 uses original purchase-maximizing K, not a new optimum.

## Random seeds

The NumPy SeedSequence inputs for entry are `[base, rep, 0]`, and for exits `[base, rep, j, 1]`. Base is 20261213 for Experiments 1–4, 20261214 for independent and structural runs. The zero-based j is the index of K in the original ordered list, not K itself:

- Experiments 1–4: 1,2,3,5,10,20,50,Unlimited,4,6,8.
- Independent and structural: 1,2,3,4,5,6,8,10,20,50,Unlimited.

Entry sequences are matched within comparisons with the same entry settings and replication index. Exit streams differ by K index. The optimized implementation uses Numba for utility calculation; the wrapper selects the archived implementation label, defaulting to the original NumPy implementation for the main series where no label exists. Later experiments use their own archived implementations. The wrapper sets OPENBLAS_NUM_THREADS=1. Exact reproducibility on other library versions is not guaranteed.

## Exit functions

For utility U, the rational function is lambda/2 × (1 − U/(alpha+|U|)); logistic is lambda/(1+exp(2U/alpha)); arctangent is lambda/2 × (1 − (2/pi) atan(pi U/(2 alpha))). These share limiting probabilities, neutral probability and slope at zero. They do not exhaust possible behavioral models.
