import pandas as pd
x=pd.read_csv('structural.csv'); assert len(x)==570 and not x.duplicated(['function','g','alpha','K','rep','tier']).any(); y=pd.read_csv('new.csv'); y=y[y.rep<3].assign(function='rational'); x=pd.concat([x,y]); plan=pd.read_csv('plan.csv',dtype={'chosen':str,'best':str}); plan=plan[plan.g.isin([.005,.05,.1]) & plan.alpha.isin([.01,1,100])]; out=[]
for p in plan.itertuples():
 for f in ['rational','logistic','arctangent']:
  d=x[(x.g==p.g)&(x.alpha==p.alpha)&(x.function==f)]; b=d[d.K=='Unlimited'];
  for k in dict.fromkeys([p.chosen,p.best]):
   a=d[d.K==k]; assert len(a)==len(b)==15; r=a.pivot(index='rep',columns='tier',values='rmst')-b.pivot(index='rep',columns='tier',values='rmst'); q=a.groupby('rep').purchases.sum()-b.groupby('rep').purchases.sum(); v=r.assign(purchases=q); out.append(dict(function=f,g=p.g,alpha=p.alpha,K=k,chosen=k==p.chosen,best=k==p.best,gain=100*q.mean()/b.groupby('rep').purchases.sum().mean(),joint=(v.mean()>0).all(),paired_joint=(v>0).all(axis=1).sum(),gini_delta=a.gini.mean()-b.gini.mean(),**{f'delta_{j}':v[j].mean() for j in v}))
z=pd.DataFrame(out); z.to_csv('results.csv',index=False); print(z.round(3).to_string(index=False)); print(z[z.best].groupby('function').agg(gain_min=('gain','min'),gain_max=('gain','max'),joint=('joint','sum'),gini_max=('gini_delta','max')))
