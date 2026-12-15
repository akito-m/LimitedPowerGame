import numpy as np, pandas as pd
from fractions import Fraction
import core,beta
from unittest.mock import patch
from pathlib import Path
# Independent individual ledger, absolute card powers, direct pairwise matrix.
def verify(model,K,g,b,fun,seed,T=24,E=8):
 rates=core.PROFILES['C']; entries=core.make_entries(T,E,seed); lam=.1; alpha=100; N0=2*E/lam
 mod=core if b==0 else beta
 people=[]; rng=np.random.default_rng(seed+100); dur=np.zeros(5); buys=dur.copy(); surv=np.zeros((T//2,5)); exits_total=dur.copy(); revenue=dur.copy(); turn=0; metrics=[]
 class Coupled:
  def binomial(self,counts,p):
   nonlocal turn,people
   for k,n in enumerate(entries[turn]):
    for _ in range(n): people.append(dict(k=k,start=turn,balance=Fraction(1 if model=='A' else 0),cards=[]))
   for a in people:
    k=a['k']; age=turn-a['start']; dur[k]+=1
    if age or model=='D': a['balance']+=Fraction(rates[k]); revenue[k]+=float(Fraction(rates[k]))
    if a['balance']>=1: a['balance']-=1; a['cards'].append(turn); buys[k]+=1
    if a['start']<T//2 and age<T//2: surv[age,k]+=1
   w=np.array([sum((1+g)**j for j in (a['cards'] if K is None else a['cards'][-K:]))+(model=='D') for a in people]); u=((w[:,None]-w)/(w[:,None]+w)).sum(axis=1); metrics.append([np.abs(w[:,None]-w).sum()/(2*len(w)*w.sum()),w.max()/(1+g)**turn,np.sort(w)[int(np.ceil(.95*len(w)))-1]/np.sort(w)[int(np.ceil(.5*len(w)))-1]])
   u*=((N0-1)/max(1,len(w)-1))**b
   if fun=='rational': prob=lam/2*(1-u/(alpha+abs(u)))
   elif fun=='logistic': prob=lam/(1+np.exp(2*u/alpha))
   else: prob=lam/2-lam/np.pi*np.arctan(np.pi*u/(2*alpha))
   keys=sorted(set((a['k'],turn-a['start']) for a in people)); groups=[np.array([i for i,a in enumerate(people) if (a['k'],turn-a['start'])==key]) for key in keys]
   assert np.array_equal(counts,[len(x) for x in groups]); assert all(np.allclose(prob[ix],q,rtol=1e-11,atol=1e-12) for ix,q in zip(groups,p))
   dead=rng.random(len(w))<prob; out=np.array([dead[ix].sum() for ix in groups]);
   for a,d in zip(people,dead): exits_total[a['k']]+=d
   people=[a for a,d in zip(people,dead) if not d]; turn+=1; return out
 with patch.object(mod.np.random,'default_rng',return_value=Coupled()):
  ts,s,c=mod.simulate(entries,K,g,lam,seed,rates=rates,alpha=alpha,function=fun,model=model,**({'beta':b,'N0':N0} if b else {}))
 assert np.array_equal(s.person_turns,dur); assert np.array_equal(s.purchases,buys); assert np.array_equal(s.final_survivors,np.bincount([a['k'] for a in people],minlength=5)); assert np.array_equal(ts.groupby('tier').exits.sum(),exits_total)
 denom=entries[:T//2].sum(axis=0); expected=surv/np.where(denom,denom,np.nan); assert np.allclose(c.pivot(index='age',columns='tier',values='survival'),expected,equal_nan=True); assert np.allclose(s.rmst,expected.sum(axis=0),equal_nan=True); assert np.allclose(revenue,(dur-(entries.sum(axis=0) if model=='A' else 0))*np.array(list(map(float,rates))))
 err=np.max(np.abs(ts.groupby("turn")[["gini","max_power","p95_median"]].first().to_numpy()-np.array(metrics)),axis=0); assert np.all(err<1e-10),err
 return dict(gini_error=err[0],power_error=err[1],ratio_error=err[2],model=model,K=str(K),g=g,beta=b,function=fun,seed=seed,T=T,E=E,status='pass')
if __name__=='__main__':
 import itertools
 rows=[]
 for model,K,g,b,fun,seed in itertools.product(['A','D'],[1,5,None],[0,.01],[0,.5,1],['rational','logistic','arctangent'],[17,29]):
  rows.append(verify(model,K,g,b,fun,seed))
 pd.DataFrame(rows).to_csv(Path(__file__).with_name('verification_results.csv'),index=False)
 print('Passed',len(rows),'coupled individual comparisons')
