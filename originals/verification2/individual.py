from fractions import Fraction
import numpy as np,pandas as pd
import lpg
from itertools import product
# Independent explicit players; couple exits by drawing binomial counts in the production cohort order, then removing that many individual identities.
class Coupled:
 def __init__(self,seed): self.rng=np.random.default_rng(seed);self.calls=[]
 def binomial(self,n,p):
  x=self.rng.binomial(n,p);self.calls.append((n.copy(),p.copy(),x.copy()));return x

def check(profile,K,g,alpha,lam,seed):
 T=40; H=20; e=lpg.make_entries(T,12,seed,d=1.5); rng=Coupled(seed+100); old=lpg.np.random.default_rng
 try:
  lpg.np.random.default_rng=lambda s:rng
  ts,s,cv=lpg.simulate(e,K,g,lam,seed,rates=lpg.PROFILES[profile],alpha=alpha)
 finally:lpg.np.random.default_rng=old
 people=[]; allp=[]; rates=list(map(Fraction,lpg.PROFILES[profile])); maxerr=0
 for t in range(T):
  for k,num in enumerate(e[t]):
   for _ in range(num):
    p=dict(k=k,start=t,balance=Fraction(1),cards=[],duration=0);people.append(p);allp.append(p)
  people.sort(key=lambda p:(p['k'],t-p['start']))
  purchases=np.zeros(5,int)
  for p in people:
   k=p['k'];p['duration']+=1
   if p['start']!=t:p['balance']+=rates[k]
   if p['balance']>=1:p['balance']-=1;p['cards'].append(t);purchases[k]+=1
  w=np.array([sum((1+g)**(j-t) for j in (p['cards'] if K is None else p['cards'][-K:])) for p in people]); u=((w[:,None]-w)/(w[:,None]+w)).sum(axis=1); prob=lam/2*(1-u/(alpha+abs(u))); groups={}
  for i,p in enumerate(people):groups.setdefault((p['k'],t-p['start']),[]).append(i)
  n,pr,x=rng.calls[t]; assert np.array_equal(n,[len(v) for v in groups.values()]); expected=np.array([prob[v[0]] for v in groups.values()]);np.testing.assert_allclose(pr,expected,atol=1e-12,rtol=1e-9);maxerr=max(maxerr,float(np.max(abs(pr-expected))))
  rows=ts[ts.turn==t+1]; np.testing.assert_array_equal(rows.purchases,purchases);np.testing.assert_array_equal(rows.population,np.bincount([p['k'] for p in people],minlength=5));np.testing.assert_allclose(rows.max_power,w.max(),atol=1e-12)
  gi=np.abs(w[:,None]-w).sum()/(2*len(w)*w.sum());np.testing.assert_allclose(rows.gini,gi,atol=1e-12)
  dead=set(); ex=np.zeros(5,int)
  for ((k,age),v),count in zip(groups.items(),x):dead.update(v[:count]);ex[k]+=count
  np.testing.assert_array_equal(rows.exits,ex);people=[p for i,p in enumerate(people) if i not in dead]
 for k in range(5):
  pp=[p for p in allp if p['k']==k]; eligible=[p for p in pp if p['start']<H]; row=s.iloc[k]; assert row.purchases==sum(len(p['cards']) for p in pp);assert row.person_turns==sum(p['duration'] for p in pp);assert row.final_survivors==sum(p['k']==k for p in people)
  if eligible:
   np.testing.assert_allclose(row.rmst,np.mean([min(p['duration'],H) for p in eligible]));np.testing.assert_allclose(cv[cv.tier==k+1].survival,[np.mean([p['duration']>=age for p in eligible]) for age in range(1,H+1)])
  else:assert np.isnan(row.rmst)
 return dict(profile=profile,K=str(K),g=g,alpha=alpha,lam=lam,seed=seed,max_probability_error=maxerr,passed=True)
if __name__=='__main__':
 results=[check(*c) for c in product(lpg.PROFILES,[1,3,None],[0,.05],[.01,100],[.1,.2],[123])];pd.DataFrame(results).to_csv('individual_results.csv',index=False);print(len(results),'passed',max(r['max_probability_error'] for r in results))
