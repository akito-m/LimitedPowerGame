import core,numpy as np,pandas as pd
T=200; E=100; R=100
rows=[]; raw=[]
for l in [.06,.1,.15]:
 q=1-l/2; a=np.arange(1,T+1); mu=E*(1-q**a)/(1-q); var=mu-E*(1-q**(2*a))/(1-q*q); obs=[]
 for r in range(R):
  e=core.make_entries(T,E,np.random.SeedSequence([20261227,r,0])); t,_,_=core.simulate(e,1,0,l,np.random.SeedSequence([20261227,r,1]),rates=core.PROFILES['C'],alpha=100); x=t.groupby('turn').population.sum().to_numpy(); obs.append(x); raw.append(dict(lam=l,rep=r,**{f't{i+1}':v for i,v in enumerate(x)}))
 obs=np.array(obs); z=(obs.mean(0)-mu)/np.sqrt(np.maximum(var,1e-20)/R); z[0]=0
 for i in range(T): rows.append(dict(lam=l,turn=i+1,expected=mu[i],observed=obs.mean(0)[i],variance=var[i],observed_variance=obs.var(0,ddof=1)[i],z=z[i]))
pd.DataFrame(rows).to_csv('neutral_summary.csv',index=False);pd.DataFrame(raw).to_csv('neutral_runs.csv',index=False)
