from pathlib import Path
import pandas as pd,numpy as np
root=Path(__file__).resolve().parent.parent
rows=[]
def read(p):return pd.read_csv(root/p)
def check(loc,source,claim,actual,digits=0):
 ok=abs(float(claim)-float(actual))<=0.5*10**(-digits)+1e-9
 rows.append([loc,source,claim,actual,digits,'PASS' if ok else 'FAIL'])
def c(loc,s, pairs):
 for claim,actual,d in pairs:check(loc,s,claim,actual,d)
m=pd.concat([pd.read_csv(f) for f in sorted((root/'LPG_AD').glob('batch_*.csv'))]);m=m[m.model=='A']; ref=m[(m.lam==.1)&(m.g==.01)]; a=ref.groupby(['K','tier'])[['revenue','rmst']].mean(); r=a.revenue.groupby('K').sum(); u='Unlimited'; s='LPG_AD/batch_*.csv'
c('5.4 reference revenue',s,[(210806,r[u],0),(278714,r['5'],0),(157894,r['1'],0),(32.2,100*(r['5']/r[u]-1),1),(76.5,100*(r['5']/r['1']-1),1)])
c('5.3 reference RMST',s,[(44.03,a.loc[(u,1),'rmst'],2),(48.16,a.loc[('5',1),'rmst'],2),(48.82,a.loc[('8',1),'rmst'],2)])
delta=a.loc['5'].revenue-a.loc[u].revenue
c('5.4 group revenue',s,[(57599,a.loc[(u,1),'revenue'],0),(62378,a.loc[('5',1),'revenue'],0),(8.3,100*delta[1]/a.loc[(u,1),'revenue'],1)]+[(v,100*delta[k]/delta.sum(),1) for k,v in [(1,7),(3,28.6),(4,32.8)]])
for k,v in enumerate([8,6,5,3,2],1):check('5.3 group RMST optimum',s,v,int(a.xs(k,level='tier').rmst.idxmax()))
q=read('LPG_RQ1_analysis/rq1_reference.csv').groupby(['g','K']).mean(numeric_only=True);s1='LPG_RQ1_analysis/rq1_reference.csv'
c('5.2 inequality',s1,[(77.46,q.loc[(.01,u),'max_power'],2),(4.90,q.loc[(.01,'5'),'max_power'],2)]+[(v,q.loc[(g,k),'gini'],4) for g,k,v in [(.01,u,.5170),(.01,'5',.1252),(.005,u,.5408),(.02,u,.4744),(.005,'5',.1201),(.02,'5',.1348)]])
check('5.2 Gini reduction',s1,76,100*(1-q.loc[(.01,'5'),'gini']/q.loc[(.01,u),'gini']))
for (lam,g),z in m.groupby(['lam','g']):
 b=z.groupby(['K','tier'])[['revenue','rmst']].mean(); rr=b.revenue.groupby('K').sum(); gain=100*(rr['5']/rr[u]-1); expected={(.06,.005):31.66,(.06,.01):29.55,(.06,.02):25.13,(.1,.005):33.69,(.1,.01):32.21,(.1,.02):29.16,(.15,.005):27.18,(.15,.01):26.32,(.15,.02):23.54};check(f'Table 4 {lam}/{g}',s,expected[lam,g],gain,2);check(f'Abstract joint {lam}/{g}',s,1,int((b.loc['5']>b.loc[u]).all().all() and rr.idxmax()=='5'))
p=read('LPG_population/turns.csv');p=p[p.turn>100].groupby(['K','tier']).mean(numeric_only=True);s2='LPG_population/turns.csv'
for k,vals in [(u,[375.1,435.9,496.6,451.2,405.4]),('5',[423.1,569.9,763.1,886.8,689.1])]:
 for t,v in enumerate(vals,1):check(f'Table 3 {k} G{t}',s2,v,p.loc[(k,t),'population'],1)
c('5.3 population',s2,[(54,100*(p.loc['5'].population.sum()/p.loc[u].population.sum()-1),0),(731.65,p.loc[(u,1),'utility'],2),(266.87,p.loc[('5',1),'utility'],2),(1.89,100*p.loc[(u,1),'exit_probability'],2),(1.59,100*p.loc[('5',1),'exit_probability'],2)])
z=read('LPG_population/matched_decomposition.csv');z=z.groupby(['turn','rep'])[['population_effect','advantage_effect']].sum().mean();c('5.3 decomposition','LPG_population/matched_decomposition.csv',[(295.71,z.population_effect,2),(-478.60,z.advantage_effect,2),(62,-100*z.population_effect/z.advantage_effect,0)])
z=read('LPG_age_analysis/age_analysis.csv').groupby(['K','age']).mean(numeric_only=True);c('5.3 age','LPG_age_analysis/age_analysis.csv',[(1.15,100*z.loc[('5',4),'p'],2),(6.49,100*z.loc[(u,4),'p'],2),(70.2,100*z.loc[('5',10),'S'],1),(52.5,100*z.loc[(u,10),'S'],1)])
z=read('LPG_long/summary.csv').groupby(['K','tier']).mean(numeric_only=True);rr=z.R1000.groupby('K').sum();c('5.5 long','LPG_long/summary.csv',[(6,int(rr.idxmax()),0),(58.3,100*(rr['6']/rr[u]-1),1),(18.2,100*(z.loc[('6',1),'R1000']/z.loc[(u,1),'R1000']-1),1),(74.91,z.loc[('10',1),'RMST500'],2),(65.88,z.loc[(u,1),'RMST500'],2)])
for h,k in [(100,6),(200,8),(500,10)]:check('5.5 RMST optimum','LPG_long/summary.csv',k,int(z.xs(1,level='tier')[f'RMST{h}'].idxmax()))
z=read('LPG_long/survival.csv');z=z[z.tier==1].groupby(['K','age']).survival.mean();c('5.5 survival','LPG_long/survival.csv',[(59.6,100*z.loc[('5',20)],1),(29.6,100*z.loc[(u,20)],1),(.35,100*z.loc[('5',500)],2),(4.13,100*z.loc[(u,500)],2)])
z=read('LPG_d_pilot/combined.csv');z['revenue']=(z.person_turns-z.entrants)*z.tier.map({1:1,2:.8,3:.6,4:.4,5:.2}); z=z.groupby(['d','g','K','rep']).revenue.sum().groupby(level=[0,1,2]).mean().reset_index();z=z.groupby(['d','g'])[['K','revenue']].apply(lambda x:100*(x.revenue.max()/x.loc[x.K==u,'revenue'].iloc[0]-1)).rename('gain').reset_index();
for d,lo,hi in [(1,32.3,39.9),(1.25,30.9,36.2),(1.5,27.6,32.1),(2,23.8,28.2),(3,21,25.4)]:
 v=z[z.d==d].gain;c(f'Table 5 d={d}','LPG_d_pilot/combined.csv',[(lo,v.min(),1),(hi,v.max(),1)])
z=read('beta_audit.csv');
for beta,lo,hi,j,f in [(0,23.5,33.7,9,9),(.5,18.9,27.5,6,9),(1,15.2,23.2,3,8)]:
 v=z[z.beta==beta];c(f'Table 6 beta={beta}','beta_audit.csv',[(lo,v.gain.min(),1),(hi,v.gain.max(),1),(j,v.joint.sum(),0),(f,(v.G1best!=u).sum(),0),(9,(v.best_K.astype(str)=='5').sum(),0)])
z=read('extended_audit.csv');c('5.6 extended','extended_audit.csv',[(1.54,z[z.lam>=.5].gain.max(),2),(5.57,z[z.g==.1].gain.max(),2),(1,int(z[(z.g==.02)&(z.lam==.5)].best_K.iloc[0]==u),0)])
z=read('reference/empirical_survival_summary.csv');
for (_,v),claims in zip(z.iterrows(),[[63,53.1,33.1],[37.5,28.2,16.3],[32.9,26.5,20.8],[26.2,9.7,4.4]]):
 for col,claim in zip(['15','30','72'],claims):check(f'Table 7 {v.K} {v.group} age {col}','reference/empirical_survival_summary.csv',claim,100*v[col],1)
z=read('LPG_age_analysis/age_rmst_effect.csv').groupby('age').rmst_effect.mean();c('5.3 RMST decomposition','LPG_age_analysis/age_rmst_effect.csv',[(12.02,z[z.index<10].sum(),2),(-7.89,z[z.index>=10].sum(),2),(4.13,z.sum(),2)])
rr=m.groupby(['lam','g','rep','K']).revenue.sum().unstack();check('5.4 matched wins', 'LPG_AD/batch_*.csv',45,(rr['5']>rr[u]).sum())
z=read('reference/rq3_summary.csv');c('5.4 G1 revenue gain range','reference/rq3_summary.csv',[(3.4,z.g1_gain_pct.min(),1),(10.8,z.g1_gain_pct.max(),1),(7,(z.g1_best_K==8).sum(),0),(2,(z.g1_best_K==10).sum(),0)])
z=read('LPG_AD/summary.csv');z=z[z.model=='A'];c('5.3 G1 RMST gain range','LPG_AD/summary.csv',[(6.8,z.G1_max_gain.min(),1),(13.4,z.G1_max_gain.max(),1)])
z=read('reference/independent_replication_summary.csv');check('5.4 independent joint','reference/independent_replication_summary.csv',9,z.all_improve.sum())
for k,v in enumerate([7.58,11.37,17.06,25.59,38.39]):check('Table 2 entry share','Eq. 39',v,100*1.5**k/sum(1.5**j for j in range(5)),2)
out=pd.DataFrame(rows,columns=['location','source','printed','computed','decimals','status']);out.to_csv(root/'checks/manuscript_claims.csv',index=False);print(out.status.value_counts());print(out[out.status=='FAIL'].to_string(index=False))
