import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
import sys
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../LPG_long')
s=pd.read_csv(root/'summary.csv'); c=pd.read_csv(root/'survival.csv'); ks=['1','2','3','4','5','6','8','10','20','50','Unlimited']; labels=ks[:-1]+['∞']; x=range(len(ks))
assert len(s)==275 and not s.duplicated(['K','rep','tier']).any()
assert ((s.revenue-(s.person_turns-s.entrants)*(1.2-.2*s.tier)).abs()<1e-6).all()
a=s.groupby(['K','rep'])[['R200','R1000']].sum().groupby('K').mean().reindex(ks); b=s[s.tier==1].groupby('K')[['R1000','RMST100','RMST200','RMST500']].mean().reindex(ks)
a.join(b.rename(columns={'R1000':'G1_R1000'})).to_csv('long_summary.csv')
fig,ax=plt.subplots(1,2,figsize=(8,3.1)); base=a.loc['Unlimited'];
for h in [200,1000]: ax[0].plot(x,a[f'R{h}']/base[f'R{h}'],marker='o',label=f'T = {h}')
for h in [100,200,500]: ax[1].plot(x,b[f'RMST{h}'],marker='o',label=f'H = {h}')
for q in ax:q.set_xticks(list(x),labels);q.set_xlabel('Deployment limit K');q.legend(frameon=False);q.grid(alpha=.2)
ax[0].set_ylabel('Revenue relative to unlimited');ax[1].set_ylabel('G1 RMST (turns)');ax[0].set_title('(a) Total revenue');ax[1].set_title('(b) Highest-spending group');fig.tight_layout();fig.savefig('long_behavior.pdf');plt.close(fig)
