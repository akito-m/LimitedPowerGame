"""Compare rendered V85 figures at 72 dpi. Optional dependency: PyMuPDF."""
import argparse,csv
from pathlib import Path
import fitz
p=argparse.ArgumentParser();p.add_argument('generated',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
root=Path(__file__).resolve().parents[1]
names=['basic_idea','competitive_utility','new_entrant_power_bound','population_compensation','rq1_gini','rq2_group_retention','rq2_age_retention','rq3_revenue','rq3_compensation','long_behavior']
with a.out.open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['figure','file','original_size','generated_size','pixel_equal'])
 for i,n in enumerate(names,1):
  with fitz.open(root/'figures'/f'{n}.pdf') as d,fitz.open(a.generated/f'{n}.pdf') as e:
   assert len(d)==len(e)==1
   x=d[0].get_pixmap(dpi=72);y=e[0].get_pixmap(dpi=72)
   same=(x.width,x.height,x.samples)==(y.width,y.height,y.samples)
   w.writerow([i,n+'.pdf',f'{x.width}x{x.height}',f'{y.width}x{y.height}',same]);print(i,n,same)
