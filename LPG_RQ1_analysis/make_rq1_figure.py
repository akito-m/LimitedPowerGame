import pandas as pd, matplotlib.pyplot as plt
x=pd.read_csv('rq1_reference.csv'); ks=['1','2','3','4','5','6','8','10','20','50','Unlimited']; fig,ax=plt.subplots(figsize=(7.2,3.6));
for (g,z),m in zip(x.groupby('g'),['o','s','^']):
 y=z.groupby('K').gini.mean().reindex(ks); ax.plot(range(len(ks)),y,marker=m,label=f'$g={g:g}$',linewidth=1.5,markersize=4)
ax.set_xticks(range(len(ks)),ks[:-1]+['$\\infty$']); ax.set_xlabel('Deployment limit $K$'); ax.set_ylabel('Gini coefficient'); ax.set_ylim(bottom=0); ax.legend(frameon=False); ax.grid(axis='y',alpha=.2); fig.tight_layout(); fig.savefig('rq1_gini.pdf')
