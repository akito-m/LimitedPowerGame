import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from lpg import *
from concurrent.futures import ProcessPoolExecutor
from itertools import product
out=Path(__file__).parent/'runs';out.mkdir(exist_ok=True)
ks=KS+[4,6,8]
def run(task):
 g,a,r,j=task; K=ks[j]; label=str(K or 'Unlimited'); f=out/f'{g}_{a}_{r}_{label}.csv'
 if f.exists(): return
 e=make_entries(1000,100,np.random.SeedSequence([20261213,r,0]),d=3)
 ts,s,cv=simulate(e,K,g,.1,np.random.SeedSequence([20261213,r,j,1]),rates=PROFILES['C'],alpha=a)
 s=s.assign(g=g,alpha=a,rep=r,K=label,d=3,lam=.1)
 late=ts[ts.turn>900]; s['late_population']=late.groupby('tier').population.mean().to_numpy(); s['late_power']=late.groupby('tier').power.mean().to_numpy();s['late_gini']=late.gini.mean();s['late_max_power']=late.max_power.mean()
 for age in [2,5,10,50,100]: s[f'survival_{age}']=cv[cv.age==age].sort_values('tier').survival.to_numpy()
 s.to_csv(f,index=False);print(g,a,r,label,flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as p: list(p.map(run,product([.005,.01,.02,.05,.1],[.01,.1,1,10,100],range(3),range(11))))
