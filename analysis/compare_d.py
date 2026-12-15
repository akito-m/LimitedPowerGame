import sys,pandas as pd
from pathlib import Path
ref=pd.read_csv(sys.argv[1],dtype={'K':str}); keys=['d','g','rep','K','tier']
for f in sorted(Path('.').glob('batch_*.csv')):
 a=pd.read_csv(f,dtype={'K':str}); b=ref[(ref.d==a.d.iloc[0])&(ref.g==a.g.iloc[0])]; pd.testing.assert_frame_equal(a.sort_values(keys).reset_index(drop=True),b.sort_values(keys).reset_index(drop=True),rtol=1e-10,atol=1e-10); print(f, a.shape,'PASS')
