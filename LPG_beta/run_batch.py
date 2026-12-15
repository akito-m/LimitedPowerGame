import sys,itertools,pandas as pd
from concurrent.futures import ProcessPoolExecutor
from run import run
if __name__=='__main__':
 b=float(sys.argv[1]); tasks=list(itertools.product([b],range(11),range(5)))
 run(tasks[0])
 with ProcessPoolExecutor(max_workers=4) as p: rows=list(p.map(run,tasks))
 df=pd.concat(rows,ignore_index=True); df.to_csv(f'pilot_{b}.csv',index=False)
