"""Audit published claims against archived per-run data; no simulation reruns."""
from generate_tables import read, metrics, compare
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import t
ROOT=Path(__file__).resolve().parents[1]
x=read('experiment1'); n=read('independent'); plan=pd.read_csv(ROOT/'originals/independent/plan.csv',dtype={'best':str,'chosen':str})
m=metrics(x,['g','alpha'],3); z=compare(m,['g','alpha']); assert z.joint_at_best.sum()==20
rows=[]
for p in plan.itertuples():
 d=n[(n.g==p.g)&(n.alpha==p.alpha)]; b=d[d.K=='Unlimited']; a=d[d.K==p.best]; v=a.pivot(index='rep',columns='tier',values='rmst')-b.pivot(index='rep',columns='tier',values='rmst'); v['purchases']=a.groupby('rep').purchases.sum()-b.groupby('rep').purchases.sum(); assert len(v)==10
 lo=v.mean()-t.ppf(.95,9)*v.std()/np.sqrt(10)
 original=z[(z.g==p.g)&(z.alpha==p.alpha)].iloc[0]; assert str(original.best_K)==p.best
 rows.append(dict(g=p.g,alpha=p.alpha,K=p.best,original_joint=original.joint_at_best,joint=bool((v.mean()>0).all()),paired_joint=int((v>0).all(axis=1).sum()),gain=100*v.purchases.mean()/b.groupby('rep').purchases.sum().mean(),purchase_lower=lo.purchases,all_lower_positive=bool((lo>0).all())))
r=pd.DataFrame(rows); assert len(r)==25 and (r.gain>0).all() and (r.purchase_lower>0).all(); assert r[r.original_joint].joint.all() and r[r.original_joint].paired_joint.eq(10).all() and r[r.original_joint].all_lower_positive.all(); assert round(r.gain.min(),1)==6.1 and round(r.gain.max(),1)==531.1
(ROOT/'outputs/verification').mkdir(parents=True,exist_ok=True)
r.to_csv(ROOT/'outputs/verification/independent_best_audit.csv',index=False)
print('PASS: 20/25 original joint at best K; 20/20 independently confirmed; 25/25 purchase gains; range',r.gain.min(),r.gain.max())
# Numerical claims in figures 6–10
run=x.drop_duplicates(['g','alpha','K','rep']).groupby(['g','alpha','K']).mean(numeric_only=True)
for g,k,col,expected,digits in [(.005,'Unlimited','late_max_power',199.23,2),(.1,'Unlimited','late_max_power',11.,2),(.005,'Unlimited','late_gini',.5153,4),(.1,'Unlimited','late_gini',.2501,4),(.005,'5','late_gini',.0332,4),(.1,'5','late_gini',.1110,4)]:
 assert round(run.loc[g,1,k][col],digits)==expected
q=m.set_index(['g','alpha','K']);
for k,col,expected in [('2','rmst1',417.2),('Unlimited','rmst1',264.7),('6','rmst4',131.0),('Unlimited','rmst4',54.8)]: assert round(q.loc[.05,1,k][col],1)==expected
for g,k,expected in [(.005,'Unlimited',1.06),(.005,'2',6.14),(.1,'Unlimited',1.89),(.1,'3',2.73)]: assert round(q.loc[g,1,k].purchases/1e6,2)==expected
p=x[(x.g==.05)&(x.alpha==100)].groupby(['K','tier']).purchases.mean(); delta=p.loc['6']-p.loc['Unlimited']; assert round(delta[1])==-21687 and round(delta[2])==-17670 and round(delta[4])==126183 and round(delta.sum())==138045
print('PASS: selected published numerical claims in Figures 6–10')
