"""Reproduce V33 Tables 1–6 from design settings and archived run data."""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
KS=['1','2','3','4','5','6','8','10','20','50','Unlimited']
FACTORS=[['g','alpha'],['lam','alpha'],['profile','d'],['E','alpha']]
LABELS=['g, alpha','lambda, alpha','Profile, d','E, alpha']
def read(name):
    return pd.read_csv(ROOT/'data'/f'{name}.csv',dtype={'K':str})
def metrics(x, factors, reps):
    keys=factors+['K','rep']
    assert not x.duplicated(keys+['tier']).any()
    assert x.groupby(keys).tier.apply(lambda s:set(s)==set(range(1,6))).all()
    assert x.groupby(factors+['K']).rep.nunique().eq(reps).all()
    assert x[['rmst','purchases']].notna().all().all()
    r=x.pivot(index=keys,columns='tier',values='rmst').rename(columns=lambda k:f'rmst{k}')
    r['purchases']=x.groupby(keys).purchases.sum()
    return r.groupby(level=factors+['K']).mean().reset_index()
def compare(m,factors):
    out=[]
    for key, d in m.groupby(factors):
        d=d.set_index('K'); b=d.loc['Unlimited']; a=d.drop(index='Unlimited')
        cols=['purchases']+[f'rmst{i}' for i in range(1,6)]
        joint=(a[cols]>b[cols]).all(axis=1)
        best=max(sorted(a.index,key=int),key=lambda k:a.loc[k,'purchases'])
        out.append(dict(zip(factors,key),best_K=int(best),gain=100*(a.loc[best,'purchases']/b.purchases-1),joint_exists=bool(joint.any()),joint_at_best=bool(joint.loc[best]),joint_limits=','.join(sorted(joint[joint].index,key=int))))
    return pd.DataFrame(out)
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    xs=[read(f'experiment{i}') for i in range(1,5)]
    ms=[metrics(x,f,3) for x,f in zip(xs,FACTORS)]
    for m,f in zip(ms,FACTORS):
        assert m.groupby(f).K.apply(lambda s:set(s)==set(KS)).all()
    tables={}
    tables[1]=pd.DataFrame([['K','Deployment limit','--',','.join(KS)],['g','Power creep rate','0.05',','.join(map(str,sorted(xs[0].g.unique())))],['lambda','Exit probability upper limit','0.1',','.join(map(str,sorted(xs[1].lam.unique())))],['alpha','Utility scale','1','0.01,0.1,1,10,100'],['E','New entrants per turn','100',','.join(map(str,sorted(xs[3].E.unique())))],['d','Entry distribution ratio','3','1.5,2,3,4'],['L','Number of resource groups','5','5'],['T','Number of turns','1000','1000']],columns=['Parameter','Description','Reference','Candidate values'])
    rates=np.array([[1,.5,.25,.125,.0625],[1,.8,.4,.2,.1],[1,.8,.6,.4,.2]]).T
    shares=100*3.**np.arange(5)/sum(3.**np.arange(5))
    tables[2]=pd.DataFrame([[i+1,n,*rates[i],f'{shares[i]:.2f}%'] for i,n in enumerate(['Highest-resource','High-resource','Middle-resource','Low-resource','Lowest-resource'])]+[['','Highest-to-lowest resource ratio',*(rates[0]/rates[-1]).astype(int),'--']],columns=['Group','Description','Profile A','Profile B','Profile C','Entry share (d=3)'])
    tables[3]=pd.DataFrame([[1,'K,g,alpha','Power creep and utility scale'],[2,'K,lambda,alpha','Player exit and utility scale'],[3,'K,d, resource profile','Resource and entry distributions'],[4,'K,E,alpha','Population scale']],columns=['Experiment','Varied parameters','Primary purpose'])
    d=ms[0].query('g == 0.005 and alpha == 1').set_index('K')
    tables[4]=pd.DataFrame({'Group':range(1,6),**{f'K={k}':[f'{d.loc[k,f"rmst{i}"]:.1f}' for i in range(1,6)] for k in ['Unlimited','2','3']}})
    rows=[]
    for i,(m,f,label) in enumerate(zip(ms,FACTORS,LABELS),1):
        z=compare(m,f); z.to_csv(out/f'table5_experiment{i}_details.csv',index=False)
        n=len(z); lo=z.gain.min(); hi=z.gain.max(); rows.append([label,n,f'{z.best_K.min()}--{z.best_K.max()}',f'{lo:.{2 if lo<.1 else 1}f}--{hi:.1f}',f'{z.joint_exists.sum()}/{n}',f'{z.joint_at_best.sum()}/{n}'])
    tables[5]=pd.DataFrame(rows,columns=['Varied factors','Combinations','Best K','Gain (%)','Joint improvement exists','Joint improvement at best K'])
    plan=pd.read_csv(ROOT/'originals/independent/plan.csv',dtype={'best':str,'chosen':str}); plan=plan[plan.g.isin([.005,.05,.1]) & plan.alpha.isin([.01,1,100])]
    x=pd.concat([read('structural'),read('independent').query('rep < 3').assign(function='rational')],ignore_index=True)
    details=[]
    for p in plan.itertuples():
        for fun in ['rational','logistic','arctangent']:
            d=x[(x.g==p.g)&(x.alpha==p.alpha)&(x.function==fun)&x.K.isin([p.best,'Unlimited'])]
            m=metrics(d,['g','alpha'],3).set_index('K'); a=m.loc[p.best]; b=m.loc['Unlimited']; cols=['purchases']+[f'rmst{i}' for i in range(1,6)]
            details.append(dict(function=fun,g=p.g,alpha=p.alpha,K=p.best,gain=100*(a.purchases/b.purchases-1),joint=bool((a[cols]>b[cols]).all()),gini_delta=d[d.K==p.best].gini.mean()-d[d.K=='Unlimited'].gini.mean()))
    z=pd.DataFrame(details); z.to_csv(out/'table6_details.csv',index=False)
    rows=[]
    for fun in ['rational','logistic','arctangent']:
        d=z[z.function==fun]; assert len(d)==9
        rows.append([fun.capitalize(),f'{d.gain.min():.1f}--{d.gain.max():.1f}',f'{d.joint.sum()}/9','--' if d.gini_delta.isna().all() else f'{(d.gini_delta<0).sum()}/9'])
    tables[6]=pd.DataFrame(rows,columns=['Exit function','Purchase increase (%)','Joint improvement','Lower Gini'])
    for i,t in tables.items():
        t.to_csv(out/f'table{i}.csv',index=False)
        (out/f'table{i}.tex').write_text(t.to_latex(index=False,escape=True),encoding='utf-8')
        print(f'Table {i}\n{t.to_string(index=False)}\n')
    # Check published rounded values; fail loudly if archived data differ.
    assert tables[4].iloc[:,1:].values.tolist()==[['112.8','429.0','395.4'],['84.2','379.1','356.0'],['59.2','374.7','321.1'],['35.3','333.3','283.2'],['16.6','69.1','116.0']]
    assert tables[5].iloc[:,1:].values.tolist()==[[25,'2--6','6.6--532.7','21/25','20/25'],[20,'2--8','4.9--164.3','16/20','16/20'],[12,'2--4','35.8--145.7','12/12','12/12'],[20,'3--8','0.07--91.7','16/20','15/20']]
    assert tables[6].iloc[:,1:].values.tolist()==[['5.3--532.1','6/9','--'],['30.4--535.7','9/9','9/9'],['15.3--532.2','7/9','9/9']]
    print('PASS: all displayed numerical cells in Tables 4–6 match V33.')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,default=ROOT/'outputs/tables'); main(p.parse_args().out)
