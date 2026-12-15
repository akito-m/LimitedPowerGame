"""LPG, exact stochastic cohort simulation for rational resource rates."""
import argparse, json
from fractions import Fraction
from pathlib import Path
import numpy as np
import pandas as pd
from numba import njit

@njit(cache=True, fastmath=False)
def utility(w,m):
    U=np.zeros(len(w)); pos=np.zeros(len(w)); neg=np.zeros(len(w))
    for i in range(len(w)):
        for j in range(i):
            v=(w[i]-w[j])/(w[i]+w[j])
            a=v*m[j]; b=v*m[i]
            U[i]+=a; U[j]-=b
            pos[i]+=a; neg[j]+=b
    return U,pos,neg


KS = [1,2,3,5,10,20,50,None]

PROFILES = {'A':['1','0.5','0.25','0.125','0.0625'],
            'B':['1','0.8','0.4','0.2','0.1'],
            'C':['1','0.8','0.6','0.4','0.2']}

def inventory(T, rates, K, g):
    # Exact rational purchase schedule; age zero is entry.
    owned=np.empty((len(rates),T),dtype=np.int64)
    purchase=np.empty_like(owned,dtype=bool); power=np.empty_like(owned,dtype=float)
    for k,rate in enumerate(rates):
        b=Fraction(str(rate)); assert 0<b<=1
        counts=np.array([1+(a*b.numerator)//b.denominator for a in range(T)],dtype=np.int64)
        owned[k]=counts; purchase[k]=np.diff(counts,prepend=0)>0
        cards=np.flatnonzero(purchase[k]); z=np.log1p(g)
        # Identical relative card ages produce identical floating-point power.
        for a,m in enumerate(counts):
            deployed=min(m,K) if K is not None else m
            if g==0: power[k,a]=deployed
            else: power[k,a]=np.exp(-z*(a-cards[m-deployed:m])).sum()
    return owned,purchase,power

def exit_probability(u,lam,alpha,function):
    if function == "rational": return lam/2*(1-u/(alpha+abs(u)))
    if function == "logistic":
        z=2*u/alpha; e=np.exp(-np.abs(z)); return lam*np.where(z>=0,e/(1+e),1/(1+e))
    if function == "arctangent": return lam/2*(1-2/np.pi*np.arctan(np.pi*u/(2*alpha)))
    raise ValueError(function)

def simulate(entries, K, g, lam, seed, c=2, check=True, rates=None, alpha=1, function="rational", model="A", beta=0, N0=None):
    if not 0<lam<=1 or not 0<alpha<np.inf: raise ValueError("invalid exit parameters")
    T,L=entries.shape
    if rates is None: rates=[str(Fraction(1,c**k)) for k in range(L)]
    if len(rates)!=L: raise ValueError('rate count must match tiers')
    owned,purchase,power=inventory(T,rates,K,g)
    if model == "D":
        for k,rate in enumerate(rates):
            b=Fraction(rate); counts=np.array([((a+1)*b.numerator)//b.denominator for a in range(T)])
            owned[k]=counts; purchase[k]=np.diff(counts,prepend=0)>0
            cards=np.flatnonzero(purchase[k])
            for a,m in enumerate(counts):
                deployed=min(m,K) if K is not None else m
                power[k,a]=np.exp(-np.log1p(g)*(a-cards[m-deployed:m])).sum()
    powers, inv=np.unique(power,return_inverse=True); ids=inv.reshape(L,T)
    rng=np.random.default_rng(seed); n=np.zeros((L,T),dtype=np.int64)
    dur=np.zeros(L,dtype=np.int64); buys=dur.copy(); ended=dur.copy(); cohort_buys=dur.copy(); rmst=dur.copy(); rows=[]; entry_p=np.zeros(L); second=np.zeros(L,dtype=int)
    entrants=entries.sum(axis=0); half=T//2; horizon=T-half; surv=np.zeros((horizon,L))
    for t in range(T):
        n[:,0]=entries[t]; flat=n.ravel(); active=np.flatnonzero(flat); counts=flat[active]; group=ids.ravel()[active]
        unique, ix=np.unique(group,return_inverse=True); w=powers[unique]+(np.exp(-np.log1p(g)*t) if model=="D" else 0); m=np.bincount(ix,weights=counts)
        U,pos,neg=utility(w,m);
        if beta != 0:
            scale=((N0-1)/max(1,counts.sum()-1))**beta
            U*=scale; pos*=scale; neg*=scale
        weaker=np.cumsum(m)-m
        u=U[ix]; p=exit_probability(u,lam,alpha,function); tier=active//T; ages=active%T
        def agg(v): return np.bincount(tier,weights=v,minlength=L)
        entry_p+=agg(counts*p*(ages==0)); second+=agg(counts*(owned.ravel()[active]==2)*purchase.ravel()[active]).astype(int); pop=agg(counts).astype(int); q=agg(counts*purchase.ravel()[active]).astype(int); dur+=pop; buys+=q
        # First half entrants, followed for exactly horizon turns (entry included).
        eligible=(t-ages<half)&(ages<horizon); rmst+=agg(counts*eligible).astype(int)
        np.add.at(surv,(ages[eligible],tier[eligible]),counts[eligible])
        if check:
            assert abs(m@U)<1e-8*max(1,counts.sum()**2)
            bound=min(t+1,K if K is not None else T)
            bound=bound if g==0 else -np.expm1(-np.log1p(g)*bound)/(-np.expm1(-np.log1p(g)))
            assert w.max()<=bound+(1 if model=="D" else 0)+1e-9 and np.all((p>=0)&(p<=1))
            if K==1 and g==0 and model=="A": assert np.all(w==1) and np.all(u==0) and np.all(p==lam/2)
        cum=np.cumsum(m); N=int(cum[-1]); median=w[np.searchsorted(cum,.5*N)]; p95=w[np.searchsorted(cum,.95*N)]
        gini=np.sum(m*w*(2*cum-m-N))/(N*np.sum(m*w))
        exits=rng.binomial(counts,p); ended+=agg(exits).astype(int); cohort_buys+=agg(exits*owned.ravel()[active]).astype(int)
        metrics={'population':pop,'purchases':q,'exits':agg(exits),'power':agg(counts*w[ix]),'utility':agg(counts*u),'exit_probability':agg(counts*p),'weaker':agg(counts*weaker[ix]),'positive_utility':agg(counts*pos[ix]),'negative_utility':agg(counts*neg[ix])}
        for k in range(L):
            row=dict(turn=t+1,tier=k+1,max_power=w[-1],p95_median=p95/median,gini=gini)
            for name,val in metrics.items(): row[name]=val[k] if name in ('population','purchases','exits') else val[k]/pop[k] if pop[k] else np.nan
            row['utility_per_weaker']=metrics['positive_utility'][k]/metrics['weaker'][k] if metrics['weaker'][k] else np.nan
            rows.append(row)
        flat[active]-=exits
        if t<T-1: n[:,1:]=n[:,:-1].copy(); n[:,0]=0
    assert np.array_equal(buys,cohort_buys+(n*owned).sum(axis=1))
    assert np.array_equal(entrants,ended+n.sum(axis=1))
    denom=entries[:half].sum(axis=0)
    summary=pd.DataFrame(dict(tier=np.arange(1,L+1),entrants=entrants,person_turns=dur,purchases=buys,repeat_purchases=buys-entrants,mean_observed_duration=dur/np.maximum(entrants,1),rmst=np.divide(rmst,denom,out=np.full(L,np.nan),where=denom>0),entry_exit_probability=entry_p/np.maximum(entrants,1),second_purchase_fraction=second/np.maximum(entrants,1),final_survivors=n.sum(axis=1)))
    curves=pd.DataFrame(surv/np.where(denom>0,denom,np.nan),columns=np.arange(1,L+1)).rename_axis('age').reset_index().melt('age',var_name='tier',value_name='survival'); curves.age+=1
    return pd.DataFrame(rows),summary,curves

def make_entries(T,E,seed,L=5,d=1.5):
    p=d**np.arange(L); return np.random.default_rng(seed).multinomial(E,p/p.sum(),size=T)

def validate():
    # Independent explicit card inventory oracle.
    for K in KS:
        for g in [0,.05,.2]:
            for h in [1,2,4,8,16]:
                for a in range(50):
                    cards=np.arange(0,a+1,h); cards=cards if K is None else cards[-K:]; direct=np.sum((1+g)**(cards-a).astype(float)); z=np.log1p(g); m=len(cards)
                    formula=m if g==0 else np.exp(-z*(a%h))*(-np.expm1(-z*h*m))/(-np.expm1(-z*h))
                    assert np.isclose(direct,formula)
    # Independent rational balance ledger and explicit inventory oracle.
    for rates in PROFILES.values():
        for K in KS:
            for g in [0,.05,.2]:
                owned,bought,power=inventory(60,rates,K,g)
                for k,rate in enumerate(rates):
                    balance=Fraction(1); cards=[]
                    for a in range(60):
                        if a: balance+=Fraction(rate)
                        buy=balance>=1
                        if buy: balance-=1; cards.append(a)
                        assert bought[k,a]==buy and owned[k,a]==len(cards)
                        deployed=cards if K is None else cards[-K:]
                        assert np.isclose(power[k,a],sum((1+g)**(j-a) for j in deployed))
    for rates in PROFILES.values():
        for K in KS:
            for g in [0,.05]: simulate(make_entries(40,12,5),K,g,.1,6,rates=rates)
    entries=make_entries(100,30,123); pops=[]
    for s in range(30):
        ts,_,_=simulate(entries,1,0,.1,s); pops.append(ts.groupby('turn').population.sum().to_numpy())
    expected=600*(1-.95**np.arange(1,101)); error=np.max(abs(np.mean(pops,axis=0)-expected)); assert error<30
    for K in [1,3,None]: simulate(make_entries(40,12,5),K,.05,.1,6)
    print(f'Validation passed; neutral population maximum absolute mean error: {error:.2f}')

def main():
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['validate','run']); p.add_argument('--turns',type=int,default=1000); p.add_argument('--entrants',type=int,default=100); p.add_argument('--reps',type=int,default=10); p.add_argument('--g',type=float,default=.05); p.add_argument('--lam',type=float,default=.1); p.add_argument('--alpha',type=float,default=1); p.add_argument('--seed',type=int,default=20261213); p.add_argument('--out',default='results'); p.add_argument('--profile',choices=list(PROFILES),default='A'); p.add_argument('--rates',help='comma-separated rational rates, overrides profile'); p.add_argument('--d',type=float,default=1.5); a=p.parse_args()
    if a.mode=='validate': validate(); return
    if a.turns<2 or a.entrants<1 or a.reps<1 or a.g<0 or not 0<a.lam<=1 or not 0<a.alpha<np.inf: p.error('invalid parameters')
    try:
        rates=[str(Fraction(v.strip())) for v in a.rates.split(',')] if a.rates else PROFILES[a.profile]
        if not rates or any(not 0<Fraction(v)<=1 for v in rates) or not np.isfinite(a.d) or a.d<=0: raise ValueError()
    except (ValueError,ZeroDivisionError): p.error('invalid rates or d')
    a.resolved_rates=rates; a.entry_probabilities=(a.d**np.arange(len(rates))/sum(a.d**np.arange(len(rates)))).tolist()
    out=Path(a.out);
    if out.exists() and any(out.iterdir()): p.error('output directory must be empty')
    out.mkdir(parents=True,exist_ok=True); (out/'config.json').write_text(json.dumps(vars(a),indent=2)); summaries=[]; curves=[]
    for rep in range(a.reps):
        entries=make_entries(a.turns,a.entrants,np.random.SeedSequence([a.seed,rep,0]),L=len(rates),d=a.d); np.save(out/f'entries_{rep}.npy',entries)
        for j,K in enumerate(KS):
            label='Unlimited' if K is None else str(K); ts,s,cv=simulate(entries,K,a.g,a.lam,np.random.SeedSequence([a.seed,rep,j,1]),rates=rates,alpha=a.alpha); ts.to_csv(out/f'turns_{rep}_{label}.csv',index=False)
            for df in (s,cv): df['K']=label; df['rep']=rep
            summaries.append(s); curves.append(cv); print(rep,label,int(s.purchases.sum()),flush=True)
    pd.concat(summaries).to_csv(out/'summary.csv',index=False); pd.concat(curves).to_csv(out/'survival.csv',index=False)
    from plots import plot_results
    plot_results(out)
if __name__=='__main__': main()
