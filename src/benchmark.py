from pathlib import Path
import itertools as it, json, csv, hashlib, math, sys, time, platform, os
from collections import Counter
import numpy as np
import pandas as pd
from scipy.special import ndtr
from datasets import cases as empirical_cases, quantile
from pareto import Model,INF,membership,exact_core,direct_core
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
def write(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n',encoding='utf-8',newline='\n')
def independent_project(X,model,D):
    maps=[[1+sum(model.idx[j,c] not in D for c in range(1,x)) for x in range(1,int(K)+1)] for j,K in enumerate(model.k)]
    return np.column_stack([np.asarray(mp,dtype=np.int64)[X[:,j]-1] for j,mp in enumerate(maps)])

def synth(n,m,K,rho,seed):
    rng=np.random.default_rng(seed);cov=np.full((m,m),rho);np.fill_diagonal(cov,1.)
    z=rng.standard_normal((n,m))@np.linalg.cholesky(cov).T
    return np.clip(np.floor(K*ndtr(z)).astype(int)+1,1,K)

def hist(vals,mult):
    return {('inf' if k==INF else str(int(k))):int(mult[vals==k].sum()) for k in np.unique(vals)}
def summary(name,X,model,pre=None):
    t=time.perf_counter();u,inv,mul,f,S=pre if pre is not None else model.prepare(X);t1=time.perf_counter()
    O,E,W,H=exact_core(u,S,f,model.k,model.r,model.wp,model.pp);t2=time.perf_counter()
    O2,E2=direct_core(u,S,f,model.k,model.r,np.diff(model.wp,axis=1,prepend=0),np.diff(model.pp,axis=1,prepend=0)>0)
    assert np.array_equal(O,O2) and np.array_equal(E,E2)
    T=int(model.w.sum());curves=[]
    for B in range(T+1):
        a=O>B;b=E<=B;assert np.all(~a|b)
        curves.append([B,int(a.sum()),int(b.sum()),int(mul[a].sum()),int(mul[b].sum())])
    assert np.array_equal(O==0,~f) and np.array_equal(E==0,f)
    rec=dict(case=name,n=len(X),m=model.m,K=model.k.tolist(),u=len(u),f=int(f.sum()),frontier_rows=int(mul[f].sum()),M=model.M,total_weight=T,exit_hist=hist(O[f],mul[f]),entry_hist=hist(E[~f],mul[~f]),curves=curves,status='PASS')
    return rec,(u,inv,mul,f,S,O,E,W,H),[t1-t,t2-t1]

def selections(M):return sorted({0,1,2,3,M//10,M//4,M//2,M}&set(range(M+1)))

def variants(k):
    p=Model(k); mid=[p.idx[j,K//2] for j,K in enumerate(k)]
    yield 'min3',Model(k,r=[min(3,K) for K in k]);yield 'min5',Model(k,r=[min(5,K) for K in k]);yield 'protected_mid',Model(k,p=mid)
    yield 'weight_mid3',Model(k,w=[3 if i in mid else 1 for i in range(p.M)])
    yield 'weight_axis',Model(k,w=[j+2 for j,c in p.cuts])

def maps_by_budget(model,B):
    # uniform over admissible subsets of at most B (unit cost) via exact integer DP
    groups=[[i for i,(a,c) in enumerate(model.cuts) if a==j and i not in model.P] for j in range(model.m)]
    caps=[min(len(g),int(model.k[j]-model.r[j])) for j,g in enumerate(groups)]
    table=[[0]*(B+1) for _ in range(model.m+1)];table[-1]=[1]*(B+1)
    for j in reversed(range(model.m)):
        for b in range(B+1):table[j][b]=sum(math.comb(len(groups[j]),c)*table[j+1][b-c] for c in range(min(caps[j],b)+1))
    def enum(j=0,b=B,D=()):
        if j==model.m:yield frozenset(D);return
        for c in range(min(caps[j],b)+1):
            for v in it.combinations(groups[j],c):yield from enum(j+1,b-c,D+v)
    def sample(rng):
        D=[];b=B
        for j in range(model.m):
            weights=[math.comb(len(groups[j]),c)*table[j+1][b-c] for c in range(min(caps[j],b)+1)]
            t=rng.randrange(sum(weights));c=0
            while t>=weights[c]:t-=weights[c];c+=1
            D+=rng.sample(groups[j],c);b-=c
        return frozenset(D)
    return table[0][B],enum,sample

def fixed_maps(model):
    D={frozenset()};k=model.k
    if len(set(k))==1:
        for threshold in range(2,k[0]+1):D.add(frozenset(i for i,(j,c) in enumerate(model.cuts) if c!=threshold-1))
    for g in range(2,max(k)+1):
        D.add(frozenset(i for i,(j,c) in enumerate(model.cuts) if (c-1)*min(g,k[j])//k[j]==c*min(g,k[j])//k[j]))
    return sorted([d for d in D if model.allowed(d)],key=lambda x:(len(x),tuple(sorted(x))))

def compare(name,X,model,sol,seed):
    import random
    rng=random.Random(seed);u,inv,mul,f,S,O,E,W,H=sol;records=[];cache={}
    def F(D,unpruned=False):
        key=(D,unpruned)
        if key not in cache:
            q=independent_project(u,model,D);s=q if unpruned else independent_project(S,model,D);cache[key]=membership(q,s)
        return cache[key]
    def stats(B,Ds,method,count,unpruned=False):
        union=np.zeros(len(u),bool);inter=np.ones(len(u),bool);mn=len(X);mx=0
        for D in Ds:
            a=F(D,unpruned);union|=a;inter&=a;z=int(mul[a].sum());mn=min(mn,z);mx=max(mx,z)
        p=E<=B;q=O>B;assert np.all(~union|p) and np.all(~q|inter)
        return dict(case=name,budget=B,method=method,family=str(count),scenarios=len(Ds),unique_scenarios=len(set(Ds)),missed_possible=int(mul[p&~union].sum()),spurious_necessary=int(mul[inter&~q].sum()),minimum=mn,maximum=mx,unpruned=unpruned)
    budgets=selections(model.M);maps=fixed_maps(model)
    for B in budgets:
        count,enum,sample=maps_by_budget(model,B)
        if count<=20000:
            Ds=list(enum());assert len(Ds)==count
            r=stats(B,Ds,'oracle',count,unpruned=(len(u)<=350 and (model.M<=12 or B<=3)));assert r['missed_possible']==r['spurious_necessary']==0;records.append(r)
        Ds=list(enum()) if count<=1000 else [sample(rng) for _ in range(1000)]
        records.append(stats(B,Ds,'uniform_scan',count))
        records.append(stats(B,[D for D in maps if len(D)<=B],'restricted_grid',count))
    return records

def joint_tests():
    import random
    rng=np.random.default_rng(20261202);rr=random.Random(20261202);agg=[];tim=[]
    for z in range(30):
        X=rng.integers(1,6,(30,5));model=Model([5]*5);u,inv,mul,f,S,O,E,W,H=model.solve(X)
        for size in [2,3]:
            ts=rr.sample(list(it.combinations(range(30),size)),50)
            for t in ts:
                rules=model.rules(X[list(t)],S);D,trace=model.closure(rules);D2=model.closure_scan(rules);assert D==D2
                solo=set();individual=True
                for b in X[list(t)]:
                    d,_=model.closure(model.rules([b],S));solo|=d;individual &= model.allowed(d)
                assert solo<=D
                seen=set()
                for cut,rule in trace:
                    L,G=rules[rule];assert L<=seen and cut in G and cut not in seen;seen.add(cut)
                assert seen==D and all(not L<=D or G<=D for L,G in rules)
                ok=model.allowed(D);union_ok=model.allowed(solo)
                if ok:
                    q=model.project(X,D);assert membership(q,q)[list(t)].all()
                agg.append(dict(instance=z,size=size,individual_all_feasible=bool(individual),union_admissible=bool(union_ok),joint_feasible=bool(ok),extra_cuts=len(D-solo),closure_cost=len(D),union_cost=len(solo)))
                if z==0 and t==ts[0]:
                    for rep in range(5):
                        a=time.perf_counter();d,_=model.closure(rules);b=time.perf_counter();e=model.closure_scan(rules);c=time.perf_counter();tim.append(dict(case=f'joint_{size}',rep=rep,queue=b-a,scan=c-b,construction='excluded'));assert d==e
    return agg,tim

def compression(X):
    cols=[];k=[]
    for col in X.T:
        v,inv=np.unique(col,return_inverse=True)
        if len(v)>=2:cols.append(inv+1);k.append(len(v))
    return np.array(cols).T,k

def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    cases,meta=empirical_cases();write('data_provenance.json',meta)
    main=[];times=[];sens=[];comparison=[];selected=[];timing_cases=[]
    designs=list(it.product([2,5,10],[3,5,10],[100,300,1000,3000],['independent','negative','positive'],range(10)))
    # lexicographically sorted design order, one SeedSequence child per replicate
    seeds=np.random.SeedSequence(20261201).spawn(len(designs)+3)
    for ix,(m,K,n,typ,rep) in enumerate(designs):
        name=f'syn_{m}_{K}_{n}_{typ}_{rep}';rho={'independent':0.,'positive':.7,'negative':-.9/(m-1)}[typ];x=synth(n,m,K,rho,seeds[ix]);model=Model([K]*m)
        rec,sol,tt=summary(name,x,model);rec.update(m=m,K_scalar=K,n=n,distribution=typ,rho=rho,rep=rep,seed_spawn_key=list(seeds[ix].spawn_key));main.append(rec);times.append(dict(case=name,prepare=tt[0],audit=tt[1]))
        if rep==0 and n==300 and typ=='independent':selected.append((name,x,[K]*m))
        if rep==0 and n==1000 and K==10 and typ=='independent':timing_cases.append((name,x,[K]*m))
        if (ix+1)%108==0:print('main',ix+1,flush=True)
    write('synthetic_main.json',main)
    heterogeneous=[]
    for z,(k,n,distribution,rep) in enumerate(it.product([(3,5,8),(5,7,8,5,10),(2,3,4,5,7,8,10)],[300,3000],['uniform','skewed'],range(10))):
        rng=np.random.default_rng(np.random.SeedSequence([20261129,z])); x=np.column_stack([rng.choice(np.arange(1,K+1),size=n,p=None if distribution=='uniform' else np.arange(1,K+1)/sum(range(1,K+1))) for K in k]); rec,_,_=summary(f'hetero_{z:03d}',x,Model(k));rec.update(distribution=distribution,rep=rep,seed=[20261129,z]);heterogeneous.append(rec)
    write('heterogeneous.json',heterogeneous)
    stress=[]
    for rep in range(3):stress.append((f'scale_10000_{rep}',synth(10000,5,5,0,seeds[len(designs)+rep]),[5]*5))
    stress += [('all_ties',np.tile([2,2,2,2,2],(300,1)),[5]*5),('chain',np.tile(np.arange(1,11)[:,None],(1,5)),[10]*5),('antichain',np.array([(a,b,11-a,11-b,5) for a in range(1,11) for b in range(1,11)]),[10]*5),('plateaux',np.repeat(np.array(list(it.product([1,3,5],repeat=3))),30,axis=0),[5]*3),('duplicate_heavy',np.tile(np.array([[1,2,4],[4,2,1],[2,3,2]]),(300,1)),[5]*3),('unoccupied',np.array(list(it.product([1,3,9],repeat=3))),[10]*3)]
    sr=[]
    for name,x,k in stress:
        rec,sol,tt=summary(name,x,Model(k));sr.append(rec);times.append(dict(case=name,prepare=tt[0],audit=tt[1]))
    write('stress.json',sr)
    real=[]
    for z,(name,x,k) in enumerate(cases+selected):
        print('comparison',name,flush=True);model=Model(k);rec,sol,tt=summary(name,x,model)
        if z<len(cases):real.append(rec)
        comparison.extend(compare(name,x,model,sol,20261203+z));times.append(dict(case=name,prepare=tt[0],audit=tt[1]))
        for label,v in variants(k):
            r,_,_=summary(name+'_'+label,x,v,pre=sol[:5]);sens.append(r)
        q,kk=compression(x);r,_,_=summary(name+'_observed_compression',q,Model(kk));sens.append(r)
    write('real.json',real);write('sensitivity.json',sens);write('comparators.json',comparison)
    joint,jtim=joint_tests();write('joint.json',joint)
    timings=[]
    for name,x,k in timing_cases+[cases[0],cases[2],cases[-1]]:
        model=Model(k);u,inv,mul,f,S=model.prepare(x)
        for rep in range(5):
            a=time.perf_counter();u,inv,mul,f,S=model.prepare(x);b=time.perf_counter();O,E,W,H=exact_core(u,S,f,model.k,model.r,model.wp,model.pp);c=time.perf_counter();O2,E2=direct_core(u,S,f,model.k,model.r,np.diff(model.wp,axis=1,prepend=0),np.diff(model.pp,axis=1,prepend=0)>0);d=time.perf_counter();assert np.array_equal(O,O2) and np.array_equal(E,E2)
            timings.append(dict(case=name,rep=rep,prepare=b-a,prefix=c-b,direct=d-c))
    write('timing.json',{'environment':{'python':sys.version,'numpy':np.__version__,'pandas':pd.__version__,'platform':platform.platform(),'cpu':platform.processor(),'threads':{a:os.environ.get(a) for a in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMBA_NUM_THREADS']}},'grid':times,'paired':timings,'paired_direct':'Numba explicit cut loops including small array preparation; use timing_fair.json for same-runtime comparison excluding preparation','joint_paired':jtim})
    print('DONE',len(main),len(real),len(comparison),len(sens),len(joint),flush=True)
if __name__=='__main__':main()
