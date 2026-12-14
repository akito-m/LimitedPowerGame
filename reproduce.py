"""Portable replay of archived LPG runs. Original datasets are never overwritten."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import argparse, importlib.util, sys, subprocess, tempfile, shutil
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parent
KS=['1','2','3','5','10','20','50','Unlimited','4','6','8']
NEWKS=['1','2','3','4','5','6','8','10','20','50','Unlimited']
CACHE={}
def module(name):
    if name not in CACHE:
        path=ROOT/'originals'/name/'lpg.py'
        spec=importlib.util.spec_from_file_location('lpg_'+name,path)
        m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);CACHE[name]=m
    return CACHE[name]
def replay(series, ref, T=1000):
    row=ref.iloc[0]; k=str(row.K); r=int(row.rep); g=float(row.g); a=float(row.alpha)
    later=series in ('independent','structural'); seed=20261214 if later else 20261213
    impl=str(row.get('implementation','original')).lower()
    name=series if later else ('experiment3' if impl=='numba' else 'experiment1')
    m=module(name); E=int(row.get('E',100)); d=float(row.get('d',3)); profile=row.get('profile','C'); lam=float(row.get('lam',.1))
    e=m.make_entries(T,E,np.random.SeedSequence([seed,r,0]),d=d)
    kw={'function':row['function']} if series=='structural' else {}
    ts,s,cv=m.simulate(e,None if k=='Unlimited' else int(k),g,lam,np.random.SeedSequence([seed,r,(NEWKS if later else KS).index(k),1]),rates=m.PROFILES[profile],alpha=a,**kw)
    late=ts[ts.turn>max(0,T-100)]
    if not later:
        s['late_population']=late.groupby('tier').population.mean().to_numpy();s['late_power']=late.groupby('tier').power.mean().to_numpy();s['late_gini']=late.gini.mean();s['late_max_power']=late.max_power.mean()
        for age in [2,5,10,50,100]:
            if age<=T: s[f'survival_{age}']=cv[cv.age==age].sort_values('tier').survival.to_numpy()
    if series=='structural': s['gini']=late.gini.mean()
    cols=list(s.columns); ref=ref.sort_values('tier');s=s.sort_values('tier')
    close=np.allclose(s[cols].to_numpy(float),ref[cols].to_numpy(float),rtol=1e-9,atol=1e-8,equal_nan=True) if T==1000 else None
    for col in ref.columns:
        if col not in s: s[col]=row[col]
    return s,close

def main():
    p=argparse.ArgumentParser();p.add_argument('--mode',choices=['results','smoke','verify','all','experiment1','experiment2','experiment3','experiment4','independent','structural'],required=True);p.add_argument('--limit',type=int);p.add_argument('--output',type=Path,default=ROOT/'replays');p.add_argument('--k');p.add_argument('--g',type=float);p.add_argument('--alpha',type=float);p.add_argument('--lam',type=float);p.add_argument('--rep',type=int);p.add_argument('--profile');p.add_argument('--E',type=int);p.add_argument('--d',type=float);p.add_argument('--function');a=p.parse_args()
    if a.mode=='results':
        for f in ['generate_figures.py','generate_tables.py']: subprocess.run([sys.executable,str(ROOT/'analysis'/f)],check=True)
        return
    if a.mode=='verify':
        with tempfile.TemporaryDirectory() as tmp:
            for folder,script in [('verification1','verify.py'),('verification2','individual.py')]:
                dest=Path(tmp)/folder;shutil.copytree(ROOT/'originals'/folder,dest);subprocess.run([sys.executable,script],cwd=dest,check=True)
        return
    series=['experiment1','experiment2','experiment3','experiment4','independent','structural'] if a.mode in ['all','smoke'] else [a.mode]
    for name in series:
        df=pd.read_csv(ROOT/'data'/f'{name}.csv',dtype={'K':str}); keys=[c for c in ['g','alpha','lam','profile','E','d','function','K','rep'] if c in df]
        for c in keys:
            v=getattr(a,'k' if c=='K' else c,None)
            if v is not None: df=df[df[c]==v]
        if df.empty: raise ValueError(f'No matching runs: {name}')
        out=a.output.resolve()/name;out.mkdir(parents=True,exist_ok=True)
        groups=df.groupby(keys,sort=True,dropna=False); limit=1 if a.mode=='smoke' else a.limit
        for i,(key,ref) in enumerate(groups):
            if limit is not None and i>=limit:break
            tag='_'.join(map(str,key)); target=out/(tag+('.smoke.csv' if a.mode=='smoke' else '.csv'))
            if target.exists(): print('skip',target.name);continue
            s,close=replay(name,ref,40 if a.mode=='smoke' else 1000)
            if close is False: raise RuntimeError(f'Archived result mismatch: {name} {key}')
            temp=target.with_suffix('.tmp');s.to_csv(temp,index=False);temp.replace(target);print(name,key,'smoke OK' if close is None else 'matches archive',flush=True)
if __name__=='__main__':main()
