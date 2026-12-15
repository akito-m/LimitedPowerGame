import sys,itertools,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from run import run
if __name__=='__main__':
 lam,g,beta=map(float,sys.argv[1:]); tasks=list(itertools.product([lam],[g],[beta],range(11),range(5)))
 run(tasks[0])
 with ProcessPoolExecutor(max_workers=4) as p: rows=list(p.map(run,tasks))
 pd.concat(rows,ignore_index=True).to_csv(f'batch_{lam}_{g}_{beta}.csv',index=False)
