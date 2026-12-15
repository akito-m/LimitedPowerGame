"""Reconstruct V85 Figures 1–4 from the manuscript equations, not archived images."""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

def generate(out):
    out.mkdir(parents=True, exist_ok=True)
    def save(fig,name):
        fig.savefig(out/name); plt.close(fig)
    q=np.rint(100*1.1**np.arange(8)).astype(int)
    assert q.tolist()==[100,110,121,133,146,161,177,195]
    assert sum(q)==1143 and sum(q[[0,4,7]])==441
    fig,ax=plt.subplots(figsize=(6.667,4.444)); ax.set(xlim=(0,12),ylim=(0,10)); ax.axis('off')
    def cards(indices,x,y,cols=4):
        for j,i in enumerate(indices):
            xx=x+(j%cols)*1.15; yy=y-(j//cols)*1.05
            ax.add_patch(FancyBboxPatch((xx,yy),1,.85,boxstyle='round,pad=.03',facecolor='#e4eef6',edgecolor='#52728b'))
            ax.text(xx+.5,yy+.53,str(q[i]),ha='center',fontsize=10); ax.text(xx+.5,yy+.18,f't={i+1}',ha='center',fontsize=7)
    ax.text(0,9.7,'(a) Unlimited asset deployment',weight='bold'); ax.text(0,9.05,'High spender (b = 1.0)',fontsize=9); ax.text(6.3,9.05,'Low spender (b = 0.3)',fontsize=9)
    cards(range(7,-1,-1),0,8); cards([7,4,0],6.3,8)
    ax.text(0,6.55,'8 cards | Power = 1143',fontsize=9); ax.text(6.3,6.55,'3 cards | Power = 441',fontsize=9); ax.text(6,5.95,'Power ratio = 2.59',ha='center',fontsize=10)
    ax.text(0,5.35,'(b) Limited asset deployment (K = 2)',weight='bold'); cards([7,6],0,4.15); cards([7,4],6.3,4.15)
    ax.text(2.5,4.55,'Power = 372',fontsize=9); ax.text(8.8,4.55,'Power = 341',fontsize=9); ax.text(6,3.6,'Power ratio = 1.09',ha='center',fontsize=10)
    ax.text(0,2.8,'(c) Power creep (10% per turn; rounded values)',weight='bold'); cards(range(8),0,1.35,8)
    fig.tight_layout(); save(fig,'basic_idea.pdf')
    fig=plt.figure(figsize=(9,6.1),layout='constrained'); gs=fig.add_gridspec(2,2); a=fig.add_subplot(gs[0,0]); b=fig.add_subplot(gs[0,1]); c=fig.add_subplot(gs[1,:]); r=np.geomspace(.01,100,500); a.semilogx(r,(r-1)/(r+1)); a.axhline(0,color='black',lw=.8); a.set(xlabel='Focal-to-opponent power ratio, r',ylabel='u(r)',title='(a) Pairwise competitive utility',ylim=(-1,1)); b.bar([0,100],[1/3,-1/3],width=[100,10],align='edge',alpha=.55); b.axhline(0,color='black'); b.set(xlabel='Cumulative number of opponents',ylabel='Pairwise utility',title='(b) Population-dependent utility',xlim=(0,110),yticks=[-1/3,0,1/3],yticklabels=['−1/3','0','1/3']); b.text(50,.15,'100 weaker (power 50)\nArea = 100/3',ha='center',fontsize=9); b.text(98,-.2,'10 stronger (power 200)\nArea = −10/3',ha='right',fontsize=8); b.set_ylim(-.38,.48); b.text(0,.39,'Focal power = 100; total U = 30',fontsize=9); u=np.linspace(-20,20,500); c.plot(u,.5*(1-u/(1+abs(u)))); c.set(xlabel='Total competitive utility, U',ylabel='p/λ',title='(c) Utility-dependent exit probability (α = 1)',ylim=(0,1));
    for ax in [a,b,c]: ax.grid(alpha=.2)
    save(fig,'competitive_utility.pdf')
    fig,a=plt.subplots(figsize=(7,3.8),layout='constrained'); t=np.arange(1,31)
    for g,color in [(.05,'#1769aa'),(.1,'#b2182b')]:
        for k,ls in [(np.inf,'-'),(5,'--')]:
            y=(1+g)/g*(1-(1+g)**(-np.minimum(t,k))); a.plot(t,y,ls,color=color,label=f'K = {"∞" if np.isinf(k) else k}, g = {g}')
    a.set(xlabel='Turn t',ylabel='Maximum feasible power ratio',xlim=(1,30),ylim=(0,22),xticks=[1,5,10,15,20,25,30]); a.legend(ncol=2,fontsize=8,loc='upper left'); a.grid(alpha=.2); save(fig,'new_entrant_power_bound.pdf')
    fig,a=plt.subplots(figsize=(6.6,3.9),layout='constrained')
    for r,ls,color in [(3,':','#009e73'),(5,'--','#0072b2'),(10,'-.','#e69f00'),(100,'-','#333333')]:
        rp=np.geomspace(1.00001,r,3000); y=(r-1)*(rp+1)/((r+1)*(rp-1)); mask=y<=5; a.plot(rp[mask],y[mask],ls,color=color,label=f'r = {r}'); a.plot(r,1,'.',color=color)
    a.set(xscale='log',xlim=(1,100),ylim=(.9,5.1),xlabel="Competitive power ratio after reduction, r′",ylabel="Required population multiplier, n′/n",xticks=[1,2,3,5,10,20,50,100],xticklabels=['1','2','3','5','10','20','50','100']); a.legend(title='Initial power ratio'); a.grid(axis='y',alpha=.2); save(fig,'population_compensation.pdf')
    assert np.isclose((100-1)*(10+1)/((100+1)*(10-1)),1.19801980198)
    assert np.isclose((10-1)*(2+1)/((10+1)*(2-1)),2.4545454545)
    print('Generated four theoretical figures; numerical example assertions passed.')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,required=True); generate(p.parse_args().out)
