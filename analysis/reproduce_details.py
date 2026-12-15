"""Reconstruct manuscript population decomposition and empirical table from archived raw outputs."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent.parent
x=pd.read_csv(root/'LPG_population/decomposition.csv')
x=x[(x.turn>=101)&(x.ageband=='20-39')]
a=x[x.K=='5'].merge(x[x.K=='Unlimited'],on=['turn','opponent','rep'],suffixes=('_5','_u'),validate='one_to_one')
assert len(a)==2500
a['population_effect']=(a.opponents_5-a.opponents_u)*(a.per_opponent_5+a.per_opponent_u)/2
a['advantage_effect']=(a.per_opponent_5-a.per_opponent_u)*(a.opponents_5+a.opponents_u)/2
assert np.allclose(a.population_effect+a.advantage_effect,a.contribution_5-a.contribution_u)
old=pd.read_csv(root/'LPG_population/matched_decomposition.csv')
keys=['turn','opponent','rep']; cols=['population_effect','advantage_effect']
assert np.allclose(a.set_index(keys)[cols].sort_index(),old.set_index(keys)[cols].sort_index())
a.to_csv('matched_decomposition.csv',index=False)
z=a.groupby(['turn','rep'])[cols].sum().mean(); pd.DataFrame([dict(z,offset_percent=-100*z.population_effect/z.advantage_effect)]).to_csv('population_effect_summary.csv',index=False)
print('Population decomposition:',z.to_dict())
s=pd.read_csv(root/'LPG_empirical/survival_runs.csv'); s=s[s['T']==1000].copy(); assert np.allclose(s.survival,s.weighted/s.weight)
s=s[s.age.isin([15,30,72])]; assert (s.groupby(['K','group','age']).rep.nunique()==5).all()
p=s.groupby(['K','group','age']).survival.mean().unstack(); old=pd.read_csv(root/'LPG_empirical/survival_summary.csv').set_index(['K','group']); assert np.allclose(p,old.reindex(p.index))
p.to_csv('empirical_survival_summary.csv')
e=pd.read_csv(root/'reference/empirical_approx.csv').set_index('days'); rows=[]
for group,emp in [('G1','Whales'),('G2-G5','Other paying')]:
 rows.append(['Perianez et al.',emp,*[100*e.loc[d,emp] for d in [100,200,500]]])
 for k in ['5','Unlimited']:rows.append(['LPG K='+k,group,*np.round(100*p.loc[(k,group)].values,1)])
pd.DataFrame(rows,columns=['source','group','approx_100_days','approx_200_days','approx_500_days']).to_csv('empirical_table.csv',index=False)
print('Empirical comparison reconstructed.')
