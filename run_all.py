"""Run from any directory. Archived results are never overwritten."""
import argparse, subprocess, sys, shutil, tempfile, os, json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('mode',choices=['quick','analysis','verify','full','plan']);p.add_argument('--out',type=Path,required=True);p.add_argument('--resume',action='store_true');p.add_argument('--max-stages',type=int);a=p.parse_args();out=a.out.resolve()
if (a.resume or a.max_stages is not None) and a.mode!='full': p.error('stage options require full mode')
if a.max_stages is not None and a.max_stages<1: p.error('--max-stages must be positive')
if out==ROOT or (ROOT in out.parents and a.mode=="full"): p.error('output must be outside package')
if not a.resume: out.mkdir(parents=True,exist_ok=False)
def run(d,script,*args):
 subprocess.run([sys.executable,str(script),*map(str,args)],cwd=d,check=True)
if a.mode=='plan':
 print('Main A/D: 9 batches; RQ1; population; age; independent; long; entrant distribution; extended; beta pilot/full; rational exit; empirical; 12 alternative-exit batches; rebuild inputs; analysis')
elif a.mode=='quick':
 run(out,ROOT/'analysis/quick.py')
elif a.mode=='analysis':
 run(out,ROOT/'analysis/generate_theory.py','--out',out)
 shutil.copy(ROOT/'LPG_RQ1_analysis/rq1_reference.csv',out);run(out,ROOT/'LPG_RQ1_analysis/make_rq1_figure.py')
 for s in ['generate_rq3.py','generate_long.py']:
  run(out,ROOT/'analysis'/s,ROOT/('LPG_AD' if 'rq3' in s else 'LPG_long'))
 for s in ['generate_rq2.py','aggregate_robustness.py','audit.py','reproduce_details.py']:run(out,ROOT/'analysis'/s)
elif a.mode=='verify':
 for d,scripts in [('LPG_verification',['verify.py']),('LPG_verification_extra',['verify_metrics.py','neutral.py'])]:
  shutil.copytree(ROOT/d,out/d); [run(out/d,s) for s in scripts]
 run(out/'LPG_verification',ROOT/'analysis/verify_additional.py')
else:
 from full_runner import execute
 execute(ROOT,out,a.resume,a.max_stages)
