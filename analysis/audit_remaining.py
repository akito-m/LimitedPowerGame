from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent.parent
rows=[]
def check(label,actual,expected):
 rows.append((label,str(actual),str(expected),'PASS' if actual==expected else 'FAIL'))
x=pd.read_csv(root/'LPG_d_pilot/combined.csv'); x['revenue']=(x.person_turns-x.entrants)*x.tier.map({1:1,2:.8,3:.6,4:.4,5:.2}); a=x.groupby(['d','g','K','tier'])[['revenue','rmst']].mean(); best=[]; improvements=[]
for (d,g),z in a.groupby(level=[0,1]):
 z=z.droplevel([0,1]); k=z.revenue.groupby('K').sum().idxmax(); h=z.xs(1,level='tier').rmst; best.append((d,g,int(k))); improvements.append(h[k]>h['Unlimited'])
 if d==3: check(f'5.6 d=3 g={g} G1 decline',bool(h[k]<h['Unlimited']),True)
 if d==3 and g==.02: check('5.6 d=3 g=.02 G1 optimum',h.idxmax(),'Unlimited')
for d,expected in [(1,(5,6)),(1.25,(5,5)),(1.5,(5,5)),(2,(5,5)),(3,(3,4))]:
 ks=[k for dd,g,k in best if dd==d];check(f'Table 5 d={d} best K range',(min(ks),max(ks)),expected)
check('5.6 G1 improvement count',sum(improvements),11)
b=pd.read_csv(root/'LPG_beta_full/optima.csv');check('5.6 beta=1 simultaneous aggregate/G1 gains',int((b[b.beta==1].both.fillna('').str.len()>0).sum()),8)
r=pd.read_csv(root/'reference/robustness_summary.csv'); z=r[r.series=='exit'];check('5.6 exit combinations',len(z),18);check('5.6 finite exit optima',int(((z.best_K!='Unlimited')&(z.G1_best_K!='Unlimited')).sum()),18)
z=r[(r.series=='entry')&(r.model=='D')];check('5.6 alternative entry finite optima',int(((z.best_K!='Unlimited')&(z.G1_best_K!='Unlimited')).sum()),9)
e=pd.read_csv(root/'reference/empirical_approx.csv').set_index('days')
for group,vals in [('Whales',[80,67,38]),('Other paying',[36,25,8])]:
 for day,v in zip([100,200,500],vals):check(f'Table 7 archived estimate {group} {day}',round(100*e.loc[day,group]),v)
out=pd.DataFrame(rows,columns=['claim','computed','expected','status']);out.to_csv(root/'checks/additional_claims.csv',index=False);print(out.to_string(index=False));assert (out.status=='PASS').all()
