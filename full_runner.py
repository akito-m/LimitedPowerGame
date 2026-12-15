"""Sequential full-mode checkpoints. Use one process per output directory."""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def execute(root,out,resume=False,limit=None):
    statefile=out/'full_state.json'
    fingerprint=digest(root/'SHA256SUMS')
    for line in (root/'SHA256SUMS').read_text().splitlines():
        h,rel=line.split(maxsplit=1)
        if digest(root/rel)!=h: raise RuntimeError('Package file changed: '+rel)
    if resume:
        state=json.loads(statefile.read_text())
        if state['package']!=fingerprint: raise RuntimeError('Package manifest changed')
    else:
        for d in root.glob('LPG_*'):
            if d.is_dir(): shutil.copytree(d,out/d.name,ignore=shutil.ignore_patterns('*.csv','__pycache__','*.pdf'))
        for rel in ['LPG_population/matched_decomposition.csv','LPG_empirical/survival_summary.csv']:
            shutil.copy(root/rel,out/rel)
        for d in ['analysis','reference']: shutil.copytree(root/d,out/d)
        for f in ['run_all.py','full_runner.py','SHA256SUMS']: shutil.copy(root/f,out/f)
        state={'package':fingerprint,'completed':{}}
    def save():
        tmp=statefile.with_suffix('.tmp'); tmp.write_text(json.dumps(state,indent=2)+'\n'); tmp.replace(statefile)
    def run(d,s,*args): subprocess.run([sys.executable,s,*map(str,args)],cwd=out/d,check=True)
    def stage(name,action,outputs):
        stages.append((name,action,outputs))
    def script(d,s,outputs,*args):
        stage(d+'/'+s+(' '+ ' '.join(map(str,args)) if args else ''),lambda:run(d,s,*args),[d+'/'+f for f in outputs])
    stages=[]
    for l in [.06,.1,.15]:
        for g in [.005,.01,.02]: script('LPG_AD','run.py',[f'batch_{l}_{g}.csv'],l,g)
    for d,s,files in [
        ('LPG_RQ1_analysis','rq1_analysis.py',['rq1_reference.csv']),('LPG_population','run.py',['turns.csv','summary.csv','decomposition.csv']),('LPG_independent_B','run.py',['runs.csv']),('LPG_long','run.py',['turns.csv','summary.csv','survival.csv']),('LPG_d_pilot','run.py',['results.csv']),('LPG_g_lambda_pilot','run.py',['results.csv']),('LPG_beta','run.py',['summary.csv']),('LPG_beta_full','run.py',['new_runs.csv']),('LPG_calibrated_K','run.py',['results.csv']),('LPG_empirical','run.py',['revenue_runs.csv','survival_runs.csv'])]: script(d,s,files)
    for i in range(1,13): script('LPG_robustness','run.py' if i==1 else f'run_batch{i}.py',['results.csv' if i==1 else f'results_batch{i}.csv'])
    def age():
        shutil.copy(out/'LPG_population/summary.csv',out/'LPG_age_analysis/summary.csv'); run('LPG_age_analysis','age_analysis.py')
    stage('age',age,['LPG_age_analysis/age_analysis.csv','LPG_age_analysis/age_rmst_effect.csv'])
    script('LPG_beta_full','aggregate.py',['combined.csv','optima.csv']); script('LPG_independent_B','aggregate.py',['summary.csv'])
    stage('rebuild',lambda:run('.','analysis/rebuild_inputs.py'),['LPG_d_pilot/combined.csv','LPG_robustness/results_batches1_12.csv','LPG_population/age_analysis.csv','LPG_population/age_rmst_effect.csv'])
    def analysis():
        dest=out/'analysis_results'
        if dest.exists(): shutil.rmtree(dest)
        run('.','run_all.py','analysis','--out',dest)
    stage('analysis',analysis,['analysis_results/'+f for f in ['basic_idea.pdf','competitive_utility.pdf','new_entrant_power_bound.pdf','population_compensation.pdf','rq1_gini.pdf','rq2_group_retention.pdf','rq2_age_retention.pdf','rq3_revenue.pdf','rq3_compensation.pdf','long_behavior.pdf','main_audit.csv','beta_audit.csv','extended_audit.csv','independent_audit.csv','robustness_summary.csv','empirical_table.csv','rq1_reference.csv','rq3_summary.csv','long_summary.csv','matched_decomposition.csv','population_effect_summary.csv','empirical_survival_summary.csv']])
    save(); count=0
    for name,action,outputs in stages:
        if name in state['completed']:
            if any(not (out/f).is_file() or digest(out/f)!=h for f,h in state['completed'][name].items()): raise RuntimeError('Checkpoint output changed: '+name)
            print('SKIP',name,flush=True); continue
        if limit is not None and count>=limit: break
        for f in outputs:
            if (out/f).is_file(): (out/f).unlink()
        print('RUN',name,flush=True); action()
        state['completed'][name]={f:digest(out/f) for f in outputs}; save(); count+=1
    print(f"Completed {len(state['completed'])}/{len(stages)} stages",flush=True)
