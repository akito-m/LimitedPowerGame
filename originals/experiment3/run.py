import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from lpg import *
from concurrent.futures import ProcessPoolExecutor
from itertools import product
out=Path(__file__).parent/'runs'; ks=KS+[4,6,8]
def run(task):
 profile,d,r,j=task; K=ks[j]; label=str(K or 'Unlimited'); f=out/f'{profile}_{d}_{r}_{label}.csv'
 if f.exists(): return
 e=make_entries(1000,100,np.random.SeedSequence([20261213,r,0]),d=d)
 ts,s,cv=simulate(e,K,.05,.1,np.random.SeedSequence([20261213,r,j,1]),rates=PROFILES[profile],alpha=1)
 s=s.assign(g=.05,alpha=1,rep=r,K=label,d=d,lam=.1,profile=profile,implementation='numba')
 late=ts[ts.turn>900]; s['late_population']=late.groupby('tier').population.mean().to_numpy(); s['late_power']=late.groupby('tier').power.mean().to_numpy();s['late_gini']=late.gini.mean();s['late_max_power']=late.max_power.mean()
 for age in [2,5,10,50,100]: s[f'survival_{age}']=cv[cv.age==age].sort_values('tier').survival.to_numpy()
 tmp=f.with_suffix('.tmp');s.to_csv(tmp,index=False);tmp.replace(f)
if __name__=='__main__':
 utility(np.array([1.,2.]),np.array([1.,2.]))
 tasks=[t for t in product(PROFILES,[1.5,2,3,4],range(3),range(11)) if t[:2]!=('C',3)]
 with ProcessPoolExecutor(max_workers=4) as p: list(p.map(run,tasks))
