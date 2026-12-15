"""Compare isolated supplementary reruns against the archived package."""
import sys
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent.parent
out=Path(sys.argv[1]).resolve()
files=['LPG_RQ1_analysis/rq1_reference.csv']
files += ['LPG_population/'+f+'.csv' for f in ['turns','summary','decomposition']]
files += [str(p.relative_to(root)) for p in sorted((root/'LPG_empirical').glob('hist_*.csv'))]
files += ['LPG_empirical/'+f+'.csv' for f in ['revenue_runs','survival_runs']]
files += ['LPG_calibrated_K/'+f+'.csv' for f in ['results','by_K','summary']]
for f in files:
    a=pd.read_csv(root/f); b=pd.read_csv(out/f)
    pd.testing.assert_frame_equal(a,b,rtol=1e-10,atol=1e-10)
    print(f, a.shape, 'PASS')
print(f'{len(files)} CSV comparisons passed')
