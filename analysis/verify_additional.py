import sys
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path.cwd()))
from verify import verify,core,beta
for model in ['A','D']:
 for k in [5,None]:
  for b in [0,1]:
   print(verify(model,k,.01,b,'rational',42,T=200,E=8),flush=True)
for model in ['A','D']:
 for k in [1,5,None]:
  e=core.make_entries(200,100,123)
  kw=dict(rates=core.PROFILES['C'],alpha=100,model=model)
  for a,b in zip(core.simulate(e,k,.01,.1,456,**kw),beta.simulate(e,k,.01,.1,456,beta=0,**kw)):
   pd.testing.assert_frame_equal(a,b)
print('Additional checks passed')
