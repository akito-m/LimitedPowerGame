import numpy as np,pandas as pd
from lpg import simulate,make_entries,PROFILES
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
KS=[1,2,3,4,5,6,8,10,20,50,None]
def run(task):
 k,r=task; e=make_entries(200,100,np.random.SeedSequence([20261225,r,0]),d=1.5); records=[]
 def obs(t,c,tier,a,w,u,p):
  sel=(tier==0)&(t-a<100)&(a<100)
  for age,n,prob,util in zip(a[sel],c[sel],p[sel],u[sel]):records.append((age,n,n*prob,n*util))
 _,s,curve=simulate(e,k,.01,.1,np.random.SeedSequence([20261225,r,KS.index(k),1]),rates=PROFILES['C'],alpha=100,observer=obs)
 z=pd.DataFrame(records,columns=['age','n','expected_exits','utility_sum']).groupby('age').sum().reindex(range(100),fill_value=0); z['S']=z.n/e[:100,0].sum(); z['p']=z.expected_exits/z.n; z['U']=z.utility_sum/z.n; z['K']=str(k) if k else 'Unlimited'; z['rep']=r
 assert np.isclose(z.S.sum(),s.loc[s.tier==1,'rmst'].iloc[0]); assert np.allclose(z.S,curve[curve.tier==1].survival)
 return z.reset_index()
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool: x=pd.concat(pool.map(run,[(k,r) for k in [5,None] for r in range(5)]))
 x.to_csv('age_analysis.csv',index=False)
 old=pd.read_csv('summary.csv'); a=x.groupby(['K','rep']).S.sum(); b=old[(old.tier==1)&old.K.isin(['5','Unlimited'])].set_index(['K','rep']).rmst; assert np.allclose(a,b.reindex(a.index)); print('RMST matches original')
 # exact empirical conditional hazard from cohort survival; final hazard irrelevant to RMST
 out=[]
 for r in range(5):
  v=x[x.rep==r].pivot(index='age',columns='K',values='S'); s=v['5'].values; u=v.Unlimited.values; q=s[1:]/s[:-1]; p=u[1:]/u[:-1];
  # symmetric telescoping attribution by replacing one age at a time in forward and reverse order
  def rm(z):return 1+np.cumprod(z).sum()
  effects=np.zeros(99)
  for order in [range(99),range(98,-1,-1)]:
   z=p.copy()
   for j in order:
    before=rm(z);z[j]=q[j];effects[j]+=(rm(z)-before)/2
  assert np.isclose(effects.sum(),s.sum()-u.sum())
  for j,val in enumerate(effects):out.append((r,j,val))
 pd.DataFrame(out,columns=['rep','age','rmst_effect']).to_csv('age_rmst_effect.csv',index=False)
