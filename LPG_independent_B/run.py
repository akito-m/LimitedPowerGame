import itertools,sys,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from lpg import simulate,make_entries,PROFILES
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(x):
 model,lam,g,j,rep=x
 e=make_entries(200,100,np.random.SeedSequence([20261226,rep,0]),d=1.5)
 _,s,c=simulate(e,KS[j],g,lam,np.random.SeedSequence([20261226,rep,j,1]),rates=PROFILES['C'],alpha=100,model=model)
 s['revenue']=(s.person_turns-(s.entrants if model=='A' else 0))*np.array([1,.8,.6,.4,.2]);s['S4']=c[c.age==5].sort_values('tier').survival.to_numpy()
 return s.assign(model=model,lam=lam,g=g,K='Unlimited' if KS[j] is None else str(KS[j]),rep=rep)
if __name__=='__main__':
 tasks=list(itertools.product(['A'],[.06,.1,.15],[.005,.01,.02],[3,4,5,6,10],range(10)))
 run(tasks[0])
 with ProcessPoolExecutor(max_workers=4) as p:
  rows=[]
  for i,r in enumerate(p.map(run,tasks)):
   rows.append(r)
   if (i+1)%50==0: print(i+1,flush=True)
 df=pd.concat(rows,ignore_index=True); assert len(df)==2250 and not df.duplicated(['lam','g','K','rep','tier']).any(); df.to_csv('runs.csv',index=False)
