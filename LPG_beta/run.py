import itertools,numpy as np,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from lpg import simulate,make_entries,PROFILES
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(x):
 beta,j,rep=x
 e=make_entries(200,100,np.random.SeedSequence([20261225,rep,0]),d=1.5)
 t,s,c=simulate(e,KS[j],.01,.1,np.random.SeedSequence([20261225,rep,j,1]),rates=PROFILES['C'],alpha=100,beta=beta,N0=2000)
 s['revenue']=(s.person_turns-s.entrants)*np.array([1,.8,.6,.4,.2]);s['S4']=c[c.age==5].sort_values('tier').survival.to_numpy();s['S20']=c[c.age==20].sort_values('tier').survival.to_numpy();s['S100']=c[c.age==100].sort_values('tier').survival.to_numpy();s['population_late']=t[t.turn>100].groupby('tier').population.mean().to_numpy()
 return s.assign(beta=beta,K='Unlimited' if KS[j] is None else str(KS[j]),rep=rep)
if __name__=='__main__':
 tasks=list(itertools.product([0,.25,.5,.75,1],range(11),range(5)))
 run(tasks[0])
 with ProcessPoolExecutor(max_workers=4) as p: rows=list(p.map(run,tasks))
 df=pd.concat(rows,ignore_index=True);assert len(df)==1375 and not df.duplicated(['beta','K','rep','tier']).any();df.to_csv('summary.csv',index=False)
 old=pd.read_csv('../LPG_AD/batch_0.1_0.01.csv');old=old[old.model=='A'];a=df[df.beta==0].merge(old,on=['K','rep','tier']);assert len(a)==275 and np.all(a.person_turns_x==a.person_turns_y) and np.allclose(a.rmst_x,a.rmst_y)
 for b,d in df.groupby('beta'):
  r=d.groupby('K').revenue.sum()/5; h=d[d.tier==1].groupby('K').rmst.mean(); z=d[d.tier==1].groupby('K').revenue.mean(); k=r.idxmax();print(b,k,r[k],r['Unlimited'],100*(r[k]/r['Unlimited']-1),h.idxmax(),h[k],h['Unlimited'],100*(z[k]/z['Unlimited']-1),flush=True)
