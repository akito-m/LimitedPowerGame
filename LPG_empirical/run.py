import numpy as np,pandas as pd
from lpg import simulate,make_entries,PROFILES
from concurrent.futures import ProcessPoolExecutor
rates=np.array([1,.8,.6,.4,.2])
def run(task):
 T,j,r=task; K=5 if j==4 else None; label='5' if K else 'Unlimited'
 e=make_entries(T,100,np.random.SeedSequence([20261225,r,0]),d=1.5)
 t,s,c,h=simulate(e,K,.01,.1,np.random.SeedSequence([20261225,r,j,1]),rates=PROFILES['C'],alpha=100)
 assert np.array_equal(h.sum(1),e.sum(0)); assert np.array_equal(h@np.arange(1,T+1),s.person_turns)
 x=np.sort(np.repeat((rates[:,None]*np.arange(T)).ravel(),h.ravel())); x=x[x>0]; N=len(x); total=x.sum(); assert np.isclose(total,((s.person_turns-s.entrants)*rates).sum())
 def top(p):
  a=N*p; k=int(a); return (x[N-k:].sum()+(a-k)*x[N-k-1])/total
 out=dict(T=T,K=label,rep=r,payers=N,revenue=total,gini=np.dot(2*np.arange(1,N+1)-N-1,x)/(N*total),**{f'top{p}':top(p/100) for p in [1,10,20,50]})
 c['weight']=c.tier.map(dict(enumerate(e[:T//2].sum(0),1))); c['group']=np.where(c.tier==1,'G1','G2-G5'); c['weighted']=c.survival*c.weight
 z=c.groupby(['age','group'])[['weighted','weight']].sum().reset_index();z['survival']=z.weighted/z.weight;z['T']=T;z['K']=label;z['rep']=r
 if T==1000:
  old=pd.read_csv('../LPG_long/survival.csv',dtype={'K':str});old=old[(old.K==label)&(old.rep==r)];assert np.allclose(c.survival,old.survival)
  old=pd.read_csv('../LPG_long/summary.csv',dtype={'K':str});old=old[(old.K==label)&(old.rep==r)];assert np.isclose(total,old.revenue.sum())
 pd.DataFrame(h,index=range(1,6)).to_csv(f'hist_{T}_{label}_{r}.csv')
 return out,z
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool: a=list(pool.map(run,[(T,j,r) for T in [200,1000] for j in [4,10] for r in range(5)]))
 pd.DataFrame([x[0] for x in a]).to_csv('revenue_runs.csv',index=False);pd.concat([x[1] for x in a]).to_csv('survival_runs.csv',index=False)
