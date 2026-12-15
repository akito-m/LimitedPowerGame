import pandas as pd, numpy as np, glob
from pathlib import Path
p=Path(__file__).resolve().parent.parent; w=Path.cwd()
rates={1:1,2:.8,3:.6,4:.4,5:.2}
d=pd.read_csv(p/'LPG_d_pilot/combined.csv'); s=pd.read_csv(p/'LPG_robustness/results_batches1_12.csv'); a=pd.read_csv(p/'LPG_calibrated_K/results.csv'); a=a[((a.lam==.06)&(a.alpha==300))|((a.lam==.08)&(a.alpha==100))].assign(function='rational'); s=pd.concat([s,a]); m=pd.concat([pd.read_csv(f) for f in glob.glob(str(p/'LPG_AD/batch*.csv'))]); rows=[]
for name,df,keys in [('distribution',d,['d','g']),('exit',s,['function','lam','alpha','g']),('entry',m,['model','lam','g'])]:
 assert not df.duplicated(keys+['K','rep','tier']).any()
 df=df.copy(); df['r']=(df.person_turns-df.entrants)*df.tier.map(rates)
 if name=='entry':
  df['r']=(df.person_turns-np.where(df.model=='A',df.entrants,0))*df.tier.map(rates);assert np.allclose(df.r,df.revenue)
 for k,x in df.groupby(keys):
  r=x.groupby(['K','rep']).r.sum().groupby('K').mean(); a=x.groupby(['K','tier']).rmst.mean().unstack(); b=r.idxmax(); u='Unlimited'; rows.append(dict(series=name,**dict(zip(keys,k)),runs=len(x)//5,best_K=b,gain=100*(r[b]/r[u]-1),G1_best_K=a[1].idxmax(),G1_gain_at_best=100*(a.loc[b,1]/a.loc[u,1]-1),G1_max_gain=100*(a[1].max()/a.loc[u,1]-1),joint=bool((a.loc[b]>a.loc[u]).all() and r[b]>r[u])))
out=pd.DataFrame(rows);out.to_csv(w/'robustness_summary.csv',index=False);print(out.to_string(index=False))
