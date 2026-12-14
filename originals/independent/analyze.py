import pandas as pd,numpy as np
from scipy.stats import t
x=pd.read_csv('new.csv'); plan=pd.read_csv('plan.csv',dtype={'best':str,'chosen':str}); assert len(x)==2550 and not x.duplicated(['g','alpha','K','rep','tier']).any(); out=[]
for p in plan.itertuples():
 d=x[(x.g==p.g)&(x.alpha==p.alpha)]; b=d[d.K=='Unlimited'];
 for k in dict.fromkeys([p.chosen,p.best]):
  a=d[d.K==k]; r=a.pivot(index='rep',columns='tier',values='rmst')-b.pivot(index='rep',columns='tier',values='rmst'); q=a.groupby('rep').purchases.sum()-b.groupby('rep').purchases.sum(); v=r.assign(purchases=q); lo=v.mean()-t.ppf(.95,9)*v.std()/np.sqrt(10); out.append(dict(g=p.g,alpha=p.alpha,K=k,chosen=k==p.chosen,best=k==p.best,original_joint=p.original_joint,gain=100*q.mean()/b.groupby('rep').purchases.sum().mean(),joint=bool((v.mean()>0).all()),all_positive_ci=bool((lo>0).all()),paired_joint=int((v>0).all(axis=1).sum()),**{f'delta_{j}':v[j].mean() for j in v},**{f'lower_{j}':lo[j] for j in v}))
y=pd.DataFrame(out); y.to_csv('results.csv',index=False); print(y.to_string(index=False)); print(y.groupby('chosen')[['joint','all_positive_ci']].sum()); print(y[y.best].gain.min(),y[y.best].gain.max()); print(y[y.chosen].groupby('original_joint')[['joint','all_positive_ci']].sum())
