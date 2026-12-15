from pathlib import Path
import pandas as pd,numpy as np
root=Path(__file__).resolve().parent.parent
rates={1:1,2:.8,3:.6,4:.4,5:.2}
def read(d,f):return pd.read_csv(root/d/f)
def summary(x,keys,repcount):
 assert not x.duplicated(keys+['K','rep','tier']).any()
 assert (x.groupby(keys+['K','rep']).size()==5).all()
 assert (x.groupby(keys+['K']).rep.nunique()==repcount).all()
 rows=[]
 for k,z in x.groupby(keys):
  r=z.groupby(['K','rep']).revenue.sum().groupby('K').mean();a=z.groupby(['K','tier'])[['rmst','revenue']].mean();b=r.idxmax();u='Unlimited';rows.append(dict(zip(keys,k),best_K=b,gain=100*(r[b]/r[u]-1),joint=bool((a.loc[b]>a.loc[u]).all().all()),G1best=a.xs(1,level='tier').rmst.idxmax()))
 return pd.DataFrame(rows)
m=pd.concat([pd.read_csv(f) for f in (root/'LPG_AD').glob('batch_*.csv')]);assert len(m)==4950
assert np.allclose(m.revenue,(m.person_turns-np.where(m.model=='A',m.entrants,0))*m.tier.map(rates))
a=summary(m,['model','lam','g'],5);a.to_csv('main_audit.csv',index=False);assert (a[a.model=='A'].best_K=='5').all() and a[a.model=='A'].joint.all()
b=read('LPG_beta_full','combined.csv');assert len(b)==7425;assert np.allclose(b.revenue,(b.person_turns-b.entrants)*b.tier.map(rates));b=summary(b,['beta','lam','g'],5);b.to_csv('beta_audit.csv',index=False);assert (b.best_K=='5').all()
c=read('LPG_g_lambda_pilot','results.csv');assert len(c)==4125;c['revenue']=(c.person_turns-c.entrants)*c.tier.map(rates);summary(c,['g','lam'],3).to_csv('extended_audit.csv',index=False)
d=read('LPG_independent_B','runs.csv');assert len(d)==2250;summary(d,['lam','g'],10).to_csv('independent_audit.csv',index=False)
print('Archived main, beta, extended and independent run counts and summaries checked.')
