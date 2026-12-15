import itertools,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from lpg import simulate,make_entries,PROFILES
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(x):
 lam,g,beta,j,rep=x
 e=make_entries(200,100,np.random.SeedSequence([20261225,rep,0]),d=1.5)
 t,s,c=simulate(e,KS[j],g,lam,np.random.SeedSequence([20261225,rep,j,1]),rates=PROFILES['C'],alpha=100,beta=beta,N0=200/lam)
 s['revenue']=(s.person_turns-s.entrants)*np.array([1,.8,.6,.4,.2]);s['S4']=c[c.age==5].sort_values('tier').survival.to_numpy();s['S20']=c[c.age==20].sort_values('tier').survival.to_numpy();s['S100']=c[c.age==100].sort_values('tier').survival.to_numpy();s['population_late']=t[t.turn>100].groupby('tier').population.mean().to_numpy()
 return s.assign(lam=lam,g=g,beta=beta,K='Unlimited' if KS[j] is None else str(KS[j]),rep=rep)
if __name__=='__main__':
 tasks=[x for x in itertools.product([.06,.1,.15],[.005,.01,.02],[.5,1],range(11),range(5)) if x[:2]!=(.1,.01)]
 assert len(tasks)==880
 with ProcessPoolExecutor(max_workers=4) as p: rows=list(p.map(run,tasks))
 pd.concat(rows,ignore_index=True).to_csv('new_runs.csv',index=False)
