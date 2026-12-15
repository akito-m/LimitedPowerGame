import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
import glob
root=Path(__file__).resolve().parent.parent
x=pd.concat([pd.read_csv(f) for f in glob.glob(str(root/'LPG_AD/batch*.csv'))]); x=x[x.model=='A']; ks=['1','2','3','4','5','6','8','10','20','50','Unlimited']; labels=ks[:-1]+['∞']; m=x[(x.lam==.1)&(x.g==.01)].groupby(['K','tier']).rmst.agg(['mean','std']); plt.rcParams.update({'font.size':11,'pdf.fonttype':42}); fig,ax=plt.subplots(figsize=(7,3.4));
for k in range(1,6):
 z=m.xs(k,level='tier').reindex(ks); ax.plot(range(11),z['mean'],marker=['o','s','^','D','v'][k-1],label=f'G{k}',markersize=4)
ax.set(xticks=range(11),xticklabels=labels,xlabel='Deployment limit K',ylabel='RMST (turns)'); ax.legend(ncol=5,loc='upper center',bbox_to_anchor=(.5,1.16),frameon=False); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig('rq2_group_retention.pdf'); plt.close(fig)
a=pd.read_csv(root/'LPG_population/age_analysis.csv'); fig,axs=plt.subplots(1,2,figsize=(7.5,3.1));
for k,style in [('5','-'),('Unlimited','--')]:
 z=a[a.K==k].groupby('age')[['p','S']].mean(); label='K = 5' if k=='5' else 'K = ∞'; axs[0].plot(z.index,100*z.p,style,label=label); axs[1].plot(z.index,100*z.S,style,label=label)
for ax,title,y in zip(axs,['(a) Exit probability','(b) Survival'],['Mean exit probability (%)','Survival (%)']):
 ax.set(xlabel='Turns since entry',ylabel=y,title=title); ax.grid(alpha=.2); ax.legend(frameon=False)
axs[0].set_xlim(0,40); axs[1].set_xlim(0,99); fig.tight_layout(); fig.savefig('rq2_age_retention.pdf'); plt.close(fig)
