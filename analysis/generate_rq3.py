from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../LPG_AD')
x=pd.concat([pd.read_csv(f,dtype={'K':str}) for f in sorted(src.glob('batch_*.csv'))]);x=x[x.model=='A'].copy()
assert len(x)==2475 and not x.duplicated(['lam','g','K','rep','tier']).any()
assert np.allclose(x.revenue,(x.person_turns-x.entrants)*x.tier.map({1:1,2:.8,3:.6,4:.4,5:.2}))
ks=['1','2','3','4','5','6','8','10','20','50','Unlimited']; labels=ks[:-1]+['∞']; rows=[]
plt.rcParams.update({'font.size':10,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(6.6,3.4))
for g,d in x[x.lam==.1].groupby('g'):
 r=d.groupby(['K','rep']).revenue.sum().unstack().reindex(ks)/1000
 ax.errorbar(range(11),r.mean(axis=1),yerr=r.std(axis=1),marker='o',capsize=2,label=f'g = {g:g}')
ax.set(xticks=range(11),xticklabels=labels,xlabel='Deployment limit K',ylabel='Cumulative revenue (thousands)');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig('rq3_revenue.pdf');plt.close(fig)
for (l,g),d in x.groupby(['lam','g']):
 r=d.groupby(['K','rep']).revenue.sum().unstack();m=r.mean(axis=1);k=m.idxmax();a=d.groupby(['K','tier']).revenue.mean().unstack();rm=d.groupby(['K','tier']).rmst.mean().unstack();rows.append(dict(lam=l,g=g,best_K=k,revenue=m[k],baseline=m['Unlimited'],gain_pct=100*(m[k]/m['Unlimited']-1),g1_gain_pct=100*(a.loc[k,1]/a.loc['Unlimited',1]-1),g1_best_K=a[1].idxmax(),all_revenue_gain=bool((a.loc[k]>a.loc['Unlimited']).all()),all_rmst_gain=bool((rm.loc[k]>rm.loc['Unlimited']).all()),all_rep_gain=bool((r.loc[k]>r.loc['Unlimited']).all())))
pd.DataFrame(rows).to_csv('rq3_summary.csv',index=False)
d=x[(x.lam==.1)&(x.g==.01)]; a=d.groupby(['K','tier']).revenue.agg(['mean','std']); b=a.loc['5','mean']-a.loc['Unlimited','mean'];print(b, b/b.sum());print(pd.DataFrame(rows).to_string(index=False))
fig,ax=plt.subplots(figsize=(6.3,3.2)); z=np.arange(5)
for k,off,label in [('Unlimited',-.19,'Unlimited'),('5',.19,'K = 5')]:
 ax.bar(z+off,a.loc[k,'mean']/1000,.38,yerr=a.loc[k,'std']/1000,capsize=2,label=label)
ax.set(xticks=z,xticklabels=['G1','G2','G3','G4','G5'],ylabel='Cumulative revenue (thousands)',xlabel='Spending group');ax.legend(frameon=False);ax.grid(axis='y',alpha=.2);fig.tight_layout();fig.savefig('rq3_compensation.pdf');plt.close(fig)
