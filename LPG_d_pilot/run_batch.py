import sys,itertools,pandas as pd
from run import run
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
 d,g=map(float,sys.argv[1:]);
 with ProcessPoolExecutor(max_workers=4) as pool:
  a=pd.concat(pool.map(run,itertools.product([g],[d],range(3),range(11))))
 a.to_csv(f'batch_{d}_{g}.csv',index=False)
