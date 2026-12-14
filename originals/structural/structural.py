import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import lpg, numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
ks=['1','2','3','4','5','6','8','10','20','50','Unlimited']
plan=pd.read_csv('plan.csv',dtype={'best':str,'chosen':str}); plan=plan[plan.g.isin([.005,.05,.1]) & plan.alpha.isin([.01,1,100])]
def task(x):
 f,g,a,k,r=x; e=lpg.make_entries(1000,100,np.random.SeedSequence([20261214,r,0]),d=3); ts,s,c=lpg.simulate(e,None if k=='Unlimited' else int(k),g,.1,np.random.SeedSequence([20261214,r,ks.index(k),1]),rates=lpg.PROFILES['C'],alpha=a,function=f); return s.assign(function=f,g=g,alpha=a,K=k,rep=r,gini=ts[ts.turn>900].gini.mean())
if __name__=='__main__':
 for f in ['rational','logistic','arctangent']:
  u=np.array([-1e6,-1.,0.,1.,1e6]); p=lpg.exit_probability(u,.1,1,f); assert np.all(np.diff(p)<=0) and np.isclose(p[2],.05) and np.allclose(p+p[::-1],.1)
 jobs=[(f,p.g,p.alpha,k,r) for r in range(3) for p in plan.itertuples() for f in ['logistic','arctangent'] for k in dict.fromkeys(['Unlimited',p.chosen,p.best])]
 from pathlib import Path
 done=set(pd.read_csv('structural.csv')[['function','g','alpha','K','rep']].drop_duplicates().itertuples(index=False,name=None)) if Path('structural.csv').exists() else set()
 jobs=[j for j in jobs if j not in done]
 with ProcessPoolExecutor(4) as ex:
  for i,s in enumerate(ex.map(task,jobs)):
   s.to_csv('structural.csv',mode='a',header=not Path("structural.csv").exists(),index=False); print(i+1,len(jobs),flush=True)
