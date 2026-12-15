import itertools,sys,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from lpg import simulate,make_entries,PROFILES
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(x):
 model,lam,g,j,rep=x
 e=make_entries(200,100,np.random.SeedSequence([20261225,rep,0]),d=1.5)
 _,s,c=simulate(e,KS[j],g,lam,np.random.SeedSequence([20261225,rep,j,1]),rates=PROFILES['C'],alpha=100,model=model)
 s['revenue']=(s.person_turns-(s.entrants if model=='A' else 0))*np.array([1,.8,.6,.4,.2]);s['S4']=c[c.age==5].sort_values('tier').survival.to_numpy()
 return s.assign(model=model,lam=lam,g=g,K='Unlimited' if KS[j] is None else str(KS[j]),rep=rep)
if __name__=='__main__':
 lam=float(sys.argv[1]);g=float(sys.argv[2]); tasks=list(itertools.product(['A','D'],[lam],[g],range(11),range(5)))
 run(tasks[0]);run(tasks[55]);
 with ProcessPoolExecutor(max_workers=4) as p: rows=list(p.map(run,tasks))
 df=pd.concat(rows,ignore_index=True);assert len(df)==550 and not df.duplicated(['model','lam','g','K','rep','tier']).any();df.to_csv(f'batch_{lam}_{g}.csv',index=False)
 for model,d in df.groupby('model'):
  r=d.groupby('K').revenue.sum()/5; a=d[d.tier==1].groupby('K').rmst.mean(); print(model,r.idxmax(),r.max(),r['Unlimited'],a[r.idxmax()],a['Unlimited'],flush=True)
