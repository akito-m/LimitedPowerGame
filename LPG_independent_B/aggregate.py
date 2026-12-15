import pandas as pd,numpy as np
from scipy.stats import t
x=pd.read_csv('runs.csv'); assert len(x)==2250 and not x.duplicated(['lam','g','K','rep','tier']).any(); assert np.allclose(x.revenue,(x.person_turns-x.entrants)*np.array([1,.8,.6,.4,.2])[x.tier-1]); assert x.groupby(['rep','tier']).entrants.nunique().max()==1
out=[]
for (l,g),d in x.groupby(['lam','g']):
 r=d.groupby(['rep','K']).revenue.sum().unstack(); m=r.mean(); a=d.groupby(['K','tier'])[['rmst','revenue']].mean(); delta=r['5']-r.Unlimited; ci=t.ppf(.975,9)*delta.std(ddof=1)/np.sqrt(10); z=a.loc['5']/a.loc['Unlimited']-1
 row=dict(lam=l,g=g,best=m.idxmax(),R5=m['5'],Rinf=m.Unlimited,gain=100*(m['5']/m.Unlimited-1),diff=delta.mean(),lo=delta.mean()-ci,hi=delta.mean()+ci,wins=int((delta>0).sum()),g1rev=100*z.loc[1,'revenue'],g1rmst=100*z.loc[1,'rmst'],all_improve=bool((z>0).all().all()),best_g1rmst=a.xs(1,level='tier').rmst.idxmax())
 for k in ['4','6','8']:
  v=r['5']-r[k]; h=t.ppf(.975,9)*v.std(ddof=1)/np.sqrt(10); row.update({f'diff5_{k}':v.mean(),f'lo5_{k}':v.mean()-h,f'hi5_{k}':v.mean()+h,f'pct5_{k}':100*(m['5']/m[k]-1)})
 out.append(row)
s=pd.DataFrame(out);s.to_csv('summary.csv',index=False);print(s.round(2).to_string(index=False))
