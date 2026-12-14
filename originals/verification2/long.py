import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import original as a,lpg as b,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
ks=a.KS+[4,6,8]
cases=[(1,'C',3,100,.005,1,.1,None,0),(1,'C',3,100,.005,1,.1,2,0),(2,'C',3,100,.05,10,.01,20,0),(3,'A',1.5,100,.05,1,.1,3,0),(4,'C',3,200,.05,1,.1,3,0),(4,'C',3,200,.05,100,.1,None,2)]
def run(c):
 series,profile,d,E,g,alpha,lam,K,r=c; label=str(K or 'Unlimited'); e=a.make_entries(1000,E,np.random.SeedSequence([20261213,r,0]),d=d)
 def sim(m):return m.simulate(e,K,g,lam,np.random.SeedSequence([20261213,r,ks.index(K),1]),rates=m.PROFILES[profile],alpha=alpha)
 x=sim(a); y=sim(b); ts,s,cv=y; s=s.copy(); late=ts[ts.turn>900]; s['late_population']=late.groupby('tier').population.mean().to_numpy();s['late_power']=late.groupby('tier').power.mean().to_numpy();s['late_gini']=late.gini.mean();s['late_max_power']=late.max_power.mean()
 for age in [2,5,10,50,100]:s[f'survival_{age}']=cv[cv.age==age].sort_values('tier').survival.to_numpy()
 ref=pd.read_csv('exp1.csv' if series==1 else f'../LPG_experiment{series}_complete.csv'); mask=(ref.K.astype(str)==label)&(ref.rep==r)&(ref.g==g)&(ref.alpha==alpha)&(ref.lam==lam)&(ref.d==d)
 for col,val in [('profile',profile),('E',E)]:
  if col in ref:mask &= ref[col]==val
 ref=ref[mask].sort_values('tier'); cols=list(s.columns); z=ref[cols].to_numpy(float); v=s[cols].to_numpy(float); result=dict(series=series,profile=profile,d=d,E=E,g=g,alpha=alpha,lam=lam,K=label,rep=r,counts_exact=x[0][['population','purchases','exits']].equals(y[0][['population','purchases','exits']]),all_close=all(np.allclose(p.to_numpy(float),q.to_numpy(float),rtol=1e-9,atol=1e-8,equal_nan=True) for p,q in zip(x,y)),saved_rows=len(ref),saved_close=z.shape==v.shape and np.allclose(z,v,rtol=1e-9,atol=1e-8,equal_nan=True),max_population=int(ts.groupby('turn').population.sum().max()))
 print(result,flush=True);return result
if __name__=='__main__':
 b.utility(np.array([1.,2.]),np.array([1.,2.]));
 with ProcessPoolExecutor(max_workers=4) as p: results=list(p.map(run,cases))
 pd.DataFrame(results).to_csv('long_results.csv',index=False)
