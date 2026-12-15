import numpy as np,pandas as pd
from lpg import simulate,make_entries,PROFILES
from concurrent.futures import ProcessPoolExecutor
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(task):
 j,r=task;k=KS[j];e=make_entries(1000,100,np.random.SeedSequence([20261225,r,0]),d=1.5)
 t,s,c=simulate(e,k,.01,.1,np.random.SeedSequence([20261225,r,j,1]),rates=PROFILES['C'],alpha=100)
 t['revenue']=(t.population-e.ravel())*np.tile([1,.8,.6,.4,.2],1000)
 s['revenue']=(s.person_turns-s.entrants)*np.array([1,.8,.6,.4,.2]);assert np.allclose(t.groupby('tier').revenue.sum(),s.revenue)
 for h in [100,200,500]:s[f'RMST{h}']=c[c.age<=h].groupby('tier').survival.sum().values
 for h in [200,1000]:s[f'R{h}']=t[t.turn<=h].groupby('tier').revenue.sum().values
 for z in [t,s,c]:z['K']=str(k) if k else 'Unlimited';z['rep']=r
 return t,s,c
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as p: results=list(p.map(run,[(j,r) for j in range(11) for r in range(5)]))
 for i,name in enumerate(['turns','summary','survival']):pd.concat([x[i] for x in results]).to_csv(name+'.csv',index=False)
 print('completed',len(results))
