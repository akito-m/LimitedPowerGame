import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'LPG_AD'))
from lpg import simulate,make_entries,PROFILES
import numpy as np
for model in ['A','D']:
 for k in [1,5,None]:
  e=make_entries(24,8,123);t,s,c=simulate(e,k,.01,.1,456,rates=PROFILES['C'],alpha=100,model=model)
  assert s.entrants.sum()==192
  assert s.person_turns.sum()==t.population.sum()
  assert np.allclose(s.rmst,c.groupby('tier').survival.sum())
print('Six smoke tests passed.')
