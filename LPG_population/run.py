import numpy as np,pandas as pd
from lpg import simulate,make_entries,PROFILES
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(task):
 k,rep=task
 e=make_entries(200,100,np.random.SeedSequence([20261225,rep,0]),d=1.5)
 ts,s,c=simulate(e,k,.01,.1,np.random.SeedSequence([20261225,rep,KS.index(k),1]),rates=PROFILES['C'],alpha=100,observer=observe)
 label=str(k) if k else 'Unlimited'
 return ts.assign(K=label,rep=rep),s.assign(K=label,rep=rep),pd.DataFrame(records).assign(K=label,rep=rep)
records=[]
def observe(t,counts,tier,ages,w,u,p):
 if t==0: records.clear()
 ix=np.flatnonzero(tier==0); v=(w[ix,None]-w[None,:])/(w[ix,None]+w[None,:]); c=counts[ix]; total=c.sum()
 if not total:return
 assert np.allclose(v@counts,u[ix],atol=1e-8)
 for j in range(5):
  mask=tier==j; n=counts[mask].sum()-(j==0); contrib=v[:,mask]@counts[mask]
  for ageband,sel in [('all',np.ones(len(ix),bool)),('10-19',(ages[ix]>=10)&(ages[ix]<20)),('20-39',(ages[ix]>=20)&(ages[ix]<40))]:
   if not c[sel].sum():continue
   avg=np.average(contrib[sel],weights=c[sel]); records.append(dict(turn=t+1,opponent=j+1,ageband=ageband,focal_count=c[sel].sum(),opponents=n,contribution=avg,per_opponent=avg/n if n else 0,exit_probability=np.average(p[ix][sel],weights=c[sel])))
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool: results=list(pool.map(run,[(k,r) for k in [1,3,5,8,None] for r in range(5)]))
 for i,name in enumerate(['turns','summary','decomposition']):pd.concat([r[i] for r in results]).to_csv(name+'.csv',index=False)
