"""Rebuild intermediate inputs after raw simulation reruns."""
from pathlib import Path
import pandas as pd
import shutil
root=Path(__file__).resolve().parent.parent
p=root/'LPG_d_pilot'; d=pd.read_csv(root/'LPG_g_lambda_pilot/results.csv'); d=d[(d.lam==.1)&d.g.isin([.005,.01,.02])].assign(d=3.)
x=pd.concat([pd.read_csv(p/'results.csv'),d],ignore_index=True); assert len(x)==2475 and not x.duplicated(['d','g','K','rep','tier']).any(); x.to_csv(p/'combined.csv',index=False)
p=root/'LPG_robustness'; frames=[]
for i in range(1,13):
 f=p/('results.csv' if i==1 else f'results_batch{i}.csv'); frames.append(pd.read_csv(f).assign(function='logistic' if i<=6 else 'arctangent'))
x=pd.concat(frames,ignore_index=True); assert len(x)==3300 and not x.duplicated(['function','lam','alpha','g','K','rep','tier']).any(); x.to_csv(p/'results_batches1_12.csv',index=False)
for f in ['age_analysis.csv','age_rmst_effect.csv']: shutil.copy(root/'LPG_age_analysis'/f,root/'LPG_population'/f)
print('Intermediate inputs rebuilt')
