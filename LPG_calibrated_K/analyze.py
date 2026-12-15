import pandas as pd
import numpy as np
x=pd.read_csv('results.csv'); keys=['g','lam','alpha','K']; assert len(x)==3300 and not x.duplicated(keys+['rep','tier']).any()
a=x.groupby(keys+['rep']).purchases.sum().rename('purchases').reset_index(); b=x[x.tier==1][keys+['rep','rmst','S15','S72']]; z=a.merge(b,on=keys+['rep']); m=z.groupby(keys).mean(numeric_only=True).reset_index(); m.to_csv('by_K.csv',index=False); out=[]
for (g,l,h),v in m.groupby(keys[:3]):
 best=v.loc[v.purchases.idxmax()]; inf=v[v.K=='Unlimited'].iloc[0]; rich=v.loc[v.rmst.idxmax()]; ref=v[v.K=='4'].iloc[0]; p=z[(z.g==g)&(z.lam==l)&(z.alpha==h)].pivot(index='rep',columns='K',values=['purchases','rmst']); dif=p['rmst'][best.K]-p['rmst']['Unlimited']; out.append(dict(g=g,lam=l,alpha=h,bestK=best.K,gain=100*(best.purchases/inf.purchases-1),G1_best=best.rmst,G1_inf=inf.rmst,G1_change=100*(best.rmst/inf.rmst-1),G1_maxK=rich.K,positive_reps=int((dif>0).sum()),S15_K4=ref.S15,S72_K4=ref.S72))
s=pd.DataFrame(out);s.to_csv('summary.csv',index=False);print(s.round(3).to_string(index=False));print('all groups improved:'); t=x.groupby(keys+['tier']).rmst.mean();
for r in out:
 k=(r['g'],r['lam'],r['alpha']); print(k,r['bestK'],(t.loc[k+(r['bestK'],)]-t.loc[k+('Unlimited',)]).round(2).tolist())
