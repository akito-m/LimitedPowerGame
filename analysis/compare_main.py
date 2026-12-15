"""Compare rerun main batches with archived batches; fail on any mismatch."""
import argparse
from pathlib import Path
import pandas as pd
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('rerun',type=Path,help='Directory containing regenerated batch CSVs')
p.add_argument('--archive',type=Path,default=Path(__file__).resolve().parents[1]/'LPG_AD')
p.add_argument('--batch',action='append',help='Optional batch filename; repeat to select multiple batches. Default: all nine.')
a=p.parse_args()
files=sorted(a.batch or [f.name for f in a.archive.glob('batch_*.csv')])
if not files: raise ValueError('No archived batches found')
for name in files:
    x=pd.read_csv(a.archive/name); y=pd.read_csv(a.rerun/name)
    pd.testing.assert_frame_equal(x,y,rtol=1e-10,atol=1e-10)
    print(f'PASS {name}: {len(x)} rows, {len(x.columns)} columns')
print(f'PASS {len(files)} batches')
