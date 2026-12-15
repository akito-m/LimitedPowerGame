import pandas as pd
r=pd.read_csv('results.csv'); assert len(r)==4125
out=[]
for (g,l),d in r.groupby(['g','lam']):
 a=d.groupby(['K','rep']).agg(purchases=('purchases','sum'),pop=('late_population','sum')).groupby('K').mean(); b=d[d.tier==1].groupby('K').mean(numeric_only=True); c=d[d.tier==5].groupby('K').mean(numeric_only=True); k=a.purchases.idxmax(); u='Unlimited';out.append(dict(g=g,lam=l,K_best=k,gain=100*(a.loc[k,'purchases']/a.loc[u,'purchases']-1),K_G1=b.rmst.idxmax(),G1_best=b.loc[k,'rmst'],G1_inf=b.loc[u,'rmst'],G1_K1=b.loc['1','rmst'],G5_best=c.loc[k,'rmst'],G5_inf=c.loc[u,'rmst'],pop_best=a.loc[k,'pop'],pop_inf=a.loc[u,'pop'],G1_S15_K4=b.loc['4','S15'],G1_S72_K4=b.loc['4','S72'],G5_S5_inf=c.loc[u,'S5']))
s=pd.DataFrame(out);s.to_csv('summary.csv',index=False);print(s.round(2).to_string(index=False))
