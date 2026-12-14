import original as a,lpg as b,numpy as np,pandas as pd,itertools
from fractions import Fraction
rows=[]
for K,g,alpha in itertools.product([1,2,3,4,5,6,8,10,20,50,None],[0,.005,.05,.1],[.01,1,100]):
 e=a.make_entries(40,50,123,d=3); x=a.simulate(e,K,g,.1,456,rates=a.PROFILES['C'],alpha=alpha); y=b.simulate(e,K,g,.1,456,rates=a.PROFILES['C'],alpha=alpha)
 rows.append(dict(K=str(K),g=g,alpha=alpha,counts_exact=x[0][['population','purchases','exits']].equals(y[0][['population','purchases','exits']]),all_close=all(np.allclose(p.to_numpy(dtype=float),q.to_numpy(dtype=float),rtol=1e-9,atol=1e-8,equal_nan=True) for p,q in zip(x,y))))
df=pd.DataFrame(rows); df.to_csv('comparison.csv',index=False); print(df[['counts_exact','all_close']].sum(),len(df))
checks=0
for profile,K,g in itertools.product(a.PROFILES,[1,2,3,4,5,6,8,10,20,50,None],[0,.005,.01,.02,.05,.1]):
 rates=a.PROFILES[profile]; owned,bought,power=b.inventory(100,rates,K,g)
 for k,rate in enumerate(rates):
  balance=Fraction(1); cards=[]
  for t in range(100):
   if t: balance+=Fraction(rate)
   buy=balance>=1
   if buy: balance-=1; cards.append(t)
   assert owned[k,t]==len(cards) and bought[k,t]==buy
   assert np.isclose(power[k,t],sum((1+g)**(s-t) for s in (cards if K is None else cards[-K:])),rtol=1e-12,atol=1e-12)
   checks+=1
print('inventory checks',checks)
rng=np.random.default_rng(321)
for j in range(300):
 w=np.unique(np.exp(rng.uniform(-20,5,rng.integers(1,30)))); m=rng.integers(1,12,len(w)); individual=np.repeat(w,m); v=(individual[:,None]-individual)/(individual[:,None]+individual); ix=np.r_[0,np.cumsum(m)[:-1]]
 U,pos,neg=b.utility(w,m.astype(float)); np.testing.assert_allclose(U,v.sum(1)[ix],atol=1e-10); np.testing.assert_allclose(pos,np.maximum(v,0).sum(1)[ix],atol=1e-10); np.testing.assert_allclose(neg,np.maximum(-v,0).sum(1)[ix],atol=1e-10)
print('individual utility checks 300')
