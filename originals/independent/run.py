import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import lpg, pandas as pd, numpy as np
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
old=pd.read_csv('original_summary.csv'); old.K=old.K.astype(str); print(old.K.unique(),flush=True)
ks=['1','2','3','4','5','6','8','10','20','50','Unlimited']
plan=[]
for (g,a),d in old.groupby(['g','alpha']):
 m=d.groupby(['K','tier']).rmst.mean().unstack(); p=d.groupby('K').purchases.sum()/3; best=p.idxmax(); joint=m.gt(m.loc['Unlimited']).all(axis=1)&p.gt(p['Unlimited']); chosen=p[joint].idxmax() if joint.any() else best
 plan.append(dict(g=g,alpha=a,best=best,chosen=chosen,original_joint=bool(joint.any())))
pd.DataFrame(plan).to_csv('plan.csv',index=False)
def task(x):
 g,a,k,r=x; e=lpg.make_entries(1000,100,np.random.SeedSequence([20261214,r,0]),d=3); ts,s,c=lpg.simulate(e,None if k=='Unlimited' else int(k),g,.1,np.random.SeedSequence([20261214,r,ks.index(k),1]),rates=lpg.PROFILES['C'],alpha=a); return s.assign(g=g,alpha=a,K=k,rep=r)
if __name__=='__main__':
 jobs=[(p['g'],p['alpha'],k,r) for r in range(10) for p in plan for k in dict.fromkeys(['Unlimited',p['chosen'],p['best']])]
 done=set(pd.read_csv('new.csv')[['g','alpha','K','rep']].drop_duplicates().itertuples(index=False,name=None)) if Path('new.csv').exists() else set()
 jobs=[j for j in jobs if j not in done]
 with ProcessPoolExecutor(4) as ex:
  for i,s in enumerate(ex.map(task,jobs,chunksize=1)):
   s.to_csv('new.csv',mode='a',header=not Path('new.csv').exists(),index=False)
   if i%10==0: print(i+1,len(jobs),flush=True)
