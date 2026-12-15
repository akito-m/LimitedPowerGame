import itertools, numpy as np,pandas as pd
from lpg import simulate,make_entries,PROFILES
from concurrent.futures import ProcessPoolExecutor
ks=[1,2,3,4,5,6,8,10,20,50,None]
def run(x):
 g,pair,j,rep=x;lam,alpha=pair;d=1.5;k=ks[j]
 entries=make_entries(200,100,np.random.SeedSequence([20261218,rep,0]),d=d)
 ts,s,cv=simulate(entries,k,g,lam,np.random.SeedSequence([20261218,rep,j,1]),rates=PROFILES['C'],alpha=alpha)
 for age in [5,15,30,72,100]: s[f'S{age}']=cv[cv.age==age].sort_values('tier').survival.to_numpy()
 s['late_population']=ts[ts.turn>150].groupby('tier').population.mean().to_numpy()
 return s.assign(d=d,g=g,lam=lam,alpha=alpha,rep=rep,K='Unlimited' if k is None else str(k))
if __name__=='__main__':
 rows=[]
 with ProcessPoolExecutor(max_workers=4) as pool:
  for i,s in enumerate(pool.map(run,itertools.product([.005,.01,.02],[(.06,300),(.08,100),(.06,100),(.1,100)],range(11),range(5)))):
   rows.append(s)
   if (i+1)%5==0:
    pd.concat(rows).to_csv('results.csv',index=False);print(i+1,flush=True)
