"""Reconstruct V33 figures from formulas and archived per-run data."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
ROOT=Path(__file__).resolve().parents[1]
KS=['1','2','3','4','5','6','8','10','20','50','Unlimited']; POS=np.arange(11)
GS=[.005,.01,.02,.05,.1]
plt.rcParams.update({'font.size':11,'pdf.fonttype':42})
def main(out):
 out.mkdir(parents=True,exist_ok=True)
 x=pd.read_csv(ROOT/'data/experiment1.csv',dtype={'K':str})
 def save(f,name):
  f.tight_layout(); f.savefig(out/(name+'.pdf')); plt.close(f)
 def axis(a,y):
  a.set(xticks=POS,xticklabels=KS[:-1]+['∞'],xlabel='Deployment limit K',ylabel=y,ylim=(0,None))
 def bound(t,k,g): return -np.expm1(-np.minimum(t,k)*np.log1p(g))*(1+g)/g
 # Figure 1: illustrative rounded card values, not simulation observations.
 q=np.rint(100*1.1**np.arange(8)).astype(int)
 f,axs=plt.subplots(3,1,figsize=(9,5.6),gridspec_kw={'height_ratios':[2,1.3,1]})
 def card(a,x,y,t):
  a.add_patch(Rectangle((x,y),.78,.62,facecolor='#e7edf5',edgecolor='#52677d')); a.text(x+.39,y+.37,str(q[t-1]),ha='center');a.text(x+.39,y+.09,f't={t}',ha='center',fontsize=8)
 for a,title in zip(axs,['(a) Unlimited asset accumulation','(b) Limited asset deployment (K = 2)','(c) Power creep (10% per turn; rounded values)']):
  a.set(xlim=(0,10),ylim=(0,2.3));a.axis('off');a.set_title(title,loc='left',fontsize=11)
 a=axs[0];a.text(0,2.05,'Resource-rich player (b = 1.0)');a.text(5.2,2.05,'Resource-poor player (b = 0.3)')
 for i,t in enumerate(range(8,0,-1)):card(a,i%4,1.25-.75*(i//4),t)
 for i,t in enumerate([8,5,1]):card(a,5.2+i,1.25,t)
 a.text(0,.15,f'8 cards | Power = {q.sum()}');a.text(5.2,.15,f'3 cards | Power = {q[[7,4,0]].sum()}');a.text(4.5,-.12,f'Power ratio = {q.sum()/q[[7,4,0]].sum():.2f}',ha='center')
 a=axs[1]
 for i,t in enumerate([8,7]):card(a,i,1,t)
 for i,t in enumerate([8,5]):card(a,5.2+i,1,t)
 a.text(2,1.3,f'Power = {q[[7,6]].sum()}');a.text(7.2,1.3,f'Power = {q[[7,4]].sum()}');a.text(4.5,.3,f'Power ratio = {q[[7,6]].sum()/q[[7,4]].sum():.2f}',ha='center')
 for i in range(8):card(axs[2],i*1.2,.8,i+1)
 save(f,'basic_idea')
 # Figure 2
 f=plt.figure(figsize=(9,5.7));grid=f.add_gridspec(2,2);a=f.add_subplot(grid[0,0]);b=f.add_subplot(grid[0,1]);c=f.add_subplot(grid[1,:]);r=np.logspace(-2,2,401);a.semilogx(r,(r-1)/(r+1));a.set(title='(a) Pairwise competitive utility',xlabel='Focal-to-opponent power ratio, r',ylabel='u(r)',ylim=(-1.05,1.05));b.bar([50,105],[1/3,-1/3],width=[100,10],alpha=.45,edgecolor='black');b.axhline(0,color='black',lw=.6);b.set(title='(b) Population-dependent utility',xlabel='Cumulative number of opponents',ylabel='Pairwise utility',xlim=(0,110),ylim=(-.45,.45),yticks=[-1/3,0,1/3],yticklabels=['−1/3','0','1/3']);b.text(50,.15,'100 weaker (power 50)\nArea = 100/3',ha='center',fontsize=9);b.text(98,-.2,'10 stronger (power 200)\nArea = −10/3',ha='right',fontsize=8);b.text(55,.39,'Focal power = 100; total U = 30',ha='center',fontsize=9);u=np.linspace(-20,20,401);c.plot(u,.5*(1-u/(1+abs(u))));c.set(title='(c) Utility-dependent exit probability (α = 1)',xlabel='Total competitive utility, U',ylabel='p/λ',ylim=(0,1));save(f,'competitive_utility')
 f,a=plt.subplots(figsize=(7,4));t=np.arange(1,31)
 for g in [.05,.1]:
  for k in [np.inf,5]:a.plot(t,bound(t,k,g),label=f'K = {"∞" if np.isinf(k) else k}, g = {g}',linestyle='-' if np.isinf(k) else '--')
 a.set(xlabel='Turn t',ylabel='Maximum feasible power ratio',ylim=(0,None));a.legend(ncol=2);save(f,'new_entrant_power_bound')
 f,a=plt.subplots(figsize=(7,4));ell=np.arange(1,51)
 for g in [.01,.05,.1,.2]:a.plot(ell,100*(1-(1+g)**(-ell.astype(float))),label=f'g = {g:.2f}')
 a.set(xlabel='Age of the replaced card (turns)',ylabel='Normalized marginal power increase (%)',ylim=(0,100));a.legend();save(f,'marginal_asset_benefit')
 f,a=plt.subplots(figsize=(7,4));
 for r in [3,5,10,100]:
  rp=np.geomspace(1.00001,r,3000);m=(r-1)/(r+1)*(rp+1)/(rp-1);a.semilogx(rp[m<=5],m[m<=5],label=f'r = {r}')
 a.set(xlabel="Competitive power ratio after reduction, $r'$",ylabel="Required population multiplier, $n'/n$",ylim=(1,5),xlim=(1,100),xticks=[1,2,3,5,10,20,50,100],xticklabels=[1,2,3,5,10,20,50,100]);a.legend(title='Initial power ratio');save(f,'population_compensation')
 # Figures 6–7: population-wide statistics are repeated across the five group rows.
 run=x.drop_duplicates(['g','alpha','K','rep']); assert len(run)==825
 for col,name,y in [('late_max_power','rq1_max_power','Maximum normalized power'),('late_gini','rq1_gini','Gini coefficient')]:
  f,a=plt.subplots(figsize=(7.2,4.2))
  for g in GS:
   z=run[(run.g==g)&(run.alpha==1)].groupby('K')[col].agg(['mean','std']).reindex(KS);line=a.errorbar(POS,z['mean'],yerr=z['std'],marker='o',capsize=2,label=f'g = {g}')
   if col=='late_max_power':a.plot(POS,bound(1000,np.array([float(k) for k in KS[:-1]]+[np.inf]),g),':',color=line[0].get_color())
  axis(a,y);a.legend(ncol=2);save(f,name)
 f,a=plt.subplots(figsize=(7.2,4.2))
 for k in range(1,6):
  z=x[(x.g==.05)&(x.alpha==1)&(x.tier==k)].groupby('K').rmst.agg(['mean','std']).reindex(KS);a.errorbar(POS,z['mean'],yerr=z['std'],marker='o',markersize=3,capsize=2,label=f'Group {k}')
 axis(a,'RMST (turns)');a.legend(ncol=2,fontsize=9);a.grid(axis='y',alpha=.25);save(f,'rq2_group_retention')
 f,a=plt.subplots(figsize=(7,4));p=x.groupby(['g','alpha','K','rep']).purchases.sum()
 for g in GS:
  z=p.loc[g,1].groupby('K').agg(['mean','std']).reindex(KS)/1e6;a.errorbar(POS,z['mean'],yerr=z['std'],marker='o',capsize=2,label=f'g={g}')
 axis(a,'Cumulative purchases (millions)');a.legend();save(f,'rq3_purchases')
 f,a=plt.subplots(figsize=(6,4));z=x[(x.g==.05)&(x.alpha==100)].groupby(['K','tier']).purchases.agg(['mean','std'])/1000;t=np.arange(5)
 for k,off in [('Unlimited',-.18),('6',.18)]:a.bar(t+off,z.loc[k]['mean'],.36,yerr=z.loc[k]['std'],capsize=3,label='Unlimited' if k=='Unlimited' else 'K=6')
 a.set(xticks=t,xticklabels=range(1,6),xlabel='Resource group',ylabel='Cumulative purchases (thousands)');a.legend();save(f,'rq3_compensation')
 # Figure 11: select fixed original purchase-maximizing K, not a new optimum.
 n=pd.read_csv(ROOT/'data/independent.csv',dtype={'K':str});plan=pd.read_csv(ROOT/'originals/independent/plan.csv',dtype={'best':str});p=n.groupby(['g','alpha','K','rep']).purchases.sum().groupby(level=[0,1,2]).mean();rows=[]
 for row in plan.itertuples():rows.append((row.g,row.alpha,100*(p.loc[row.g,row.alpha,row.best]/p.loc[row.g,row.alpha,'Unlimited']-1)))
 gains=pd.DataFrame(rows,columns=['g','alpha','gain']);gains.to_csv(out/'figure11_values.csv',index=False)
 f,(a,b)=plt.subplots(1,2,figsize=(10,4))
 for al,z in gains.groupby('alpha'):a.plot(z.g,z.gain,'o-',label=f'{al:g}')
 a.set(title='(a) Independent replications',xlabel='Power creep rate g',ylabel='Purchase increase (%)');a.legend(title='α');u=np.linspace(-5,5,401);b.plot(u,.5*(1-u/(1+abs(u))),label='Rational');b.plot(u,1/(1+np.exp(2*u)),label='Logistic');b.plot(u,.5*(1-2/np.pi*np.arctan(np.pi*u/2)),label='Arctangent');b.set(title='(b) Alternative exit functions',xlabel='Normalized utility U/α',ylabel='Normalized exit probability p/λ');b.legend();save(f,'robustness_checks')
 print('Generated',len(list(out.glob('*.pdf'))),'PDF figures')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'outputs/figures');main(parser.parse_args().output)
