import itertools,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from lpg import simulate,make_entries,PROFILES
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(x):
 g,j,r=x; e=make_entries(200,100,np.random.SeedSequence([20261225,r,0]),d=1.5)
 t,s,_=simulate(e,KS[j],g,.1,np.random.SeedSequence([20261225,r,j,1]),rates=PROFILES['C'],alpha=100,model='A')
 old=pd.read_csv(f'../LPG_AD/batch_0.1_{g}.csv'); k=str(KS[j]) if KS[j] else 'Unlimited'; old=old[(old.model=='A')&(old.K==k)&(old.rep==r)].sort_values('tier'); assert np.array_equal(s.person_turns,old.person_turns)
 z=t[(t.turn>100)&(t.tier==1)]; return dict(g=g,K=k,rep=r,gini=z.gini.mean(),max_power=z.max_power.mean())
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=5) as p: rows=list(p.map(run,itertools.product([.005,.01,.02],range(11),range(5))))
 pd.DataFrame(rows).to_csv('rq1_reference.csv',index=False)
