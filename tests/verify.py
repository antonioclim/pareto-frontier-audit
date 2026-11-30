from pathlib import Path
import itertools as it,json,sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from pareto import Model,INF,membership,direct_core

def project(X, model, D):
    return np.array([[1+sum(model.idx[j,c] not in D for c in range(1,int(v))) for j,v in enumerate(row)] for row in X],dtype=np.int64)

def allmaps(model):
    avail=sorted(set(range(model.M))-model.P)
    for z in range(1<<len(avail)):
        D={c for i,c in enumerate(avail) if z>>i&1}
        if model.allowed(D):yield D

def independent(Q):
    return np.array([not any(np.all(a>=b) and np.any(a>b) for a in Q) for b in Q])

def check(X,model):
    X=model.validate(X);u,inv,mul,f,S,O,E,win,h=model.solve(X);oo=np.full(len(X),INF);ee=oo.copy();fs=[];counts=[0,0,0,0,0]
    for D in allmaps(model):
        Q=project(X,model,D);F=independent(Q);c=model.cost(D);oo[~F]=np.minimum(oo[~F],c);ee[F]=np.minimum(ee[F],c);fs.append((D,c,F));counts[0]+=1
    assert np.array_equal(O[inv],oo) and np.array_equal(E[inv],ee)
    O2,E2=model.direct(u,S);assert np.array_equal(O,O2) and np.array_equal(E,E2)
    O3,E3=direct_core(u,S,f,model.k,model.r,np.diff(model.wp,axis=1,prepend=0),np.diff(model.pp,axis=1,prepend=0)>0);assert np.array_equal(O,O3) and np.array_equal(E,E3)
    for i,b in enumerate(u):
        if O[i]<INF and f[i]:
            D,G=model.sets(S[win[i]],b);assert model.allowed(D) and model.cost(D)==O[i];Q=project(u,model,D);assert not independent(Q)[i];counts[4]+=1
        if E[i]<INF:
            _,D=model.sets(h[i],b);assert model.allowed(D) and model.cost(D)==E[i];Q=project(u,model,D);assert independent(Q)[i];assert all(D<=H for H,c,F in fs if F[np.flatnonzero(inv==i)[0]]);counts[4]+=1
        counts[1]+=1
    for B in sorted({0,*[c for D,c,F in fs]}):
        a=np.array([F for D,c,F in fs if c<=B]);assert np.array_equal(a.all(axis=0),oo>B) and np.array_equal(a.any(axis=0),ee<=B);counts[2]+=1
    for size in range(1,min(3,len(X))+1):
        for t in it.combinations(range(len(X)),size):
            rules=model.rules(X[list(t)],S);D,trace=model.closure(rules);assert D==model.closure_scan(rules);seen=set()
            for cut,rule in trace:
                L,G=rules[rule];assert L<=seen and cut in G and cut not in seen;seen.add(cut)
            assert seen==D and all(not L<=D or G<=D for L,G in rules)
            valid=[(H,c) for H,c,F in fs if F[list(t)].all()]
            if valid:assert model.allowed(D) and model.cost(D)==min(c for H,c in valid) and all(D<=H for H,c in valid)
            else:assert not model.allowed(D)
            counts[3]+=1
    return counts

def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    rng=np.random.default_rng(20261130);res={};total=np.zeros(5,dtype=int)
    for k in [(2,2,2),(3,3)]:
        pts=list(it.product(*(range(1,K+1) for K in k)));v=np.zeros(5,dtype=int);model=Model(k)
        for z in range(1,1<<len(pts)):v+=check([p for i,p in enumerate(pts) if z>>i&1],model)
        res[str(k)]={'cases':(1<<len(pts))-1,'counts':v.tolist()};total+=v
    v=np.zeros(5,dtype=int)
    for i in range(1000):
        k=[(2,3),(3,4),(2,3,4),(3,3,3),(4,4),(2,2,2,3)][i%6];n=int(rng.integers(1,11));X=rng.integers(1,np.array(k)+1,size=(n,len(k)));r=rng.integers(2,np.array(k)+1);M=sum(K-1 for K in k);w=rng.integers(1,8,size=M);p=[j for j in range(M) if rng.random()<.2]
        if i%5==0:X[:,0]=1
        if i%7==0:X[-1]=X[0]
        if i%11==0:X[:,0]=k[0]+1-X[:,0]
        v+=check(X,Model(k,r,w,p))
    total+=v;res['random']={'cases':1000,'counts':v.tolist()};bad=0
    for X in [[],[[0,1]],[[4,2]],[[1.5,2]],[[1,float('nan')]],[[1]],[[1,2,3]]]:
        try:Model([3,3]).solve(X)
        except (AssertionError,ValueError,TypeError):bad+=1
        else:raise AssertionError('invalid accepted')
    bad_model=0
    for kwargs in [{'k':[1,3]},{'k':[2.5,3]},{'k':[2,3],'r':[3,2]},{'k':[2,3],'r':[2,2.5]},{'k':[2,3],'w':[0,1,1]},{'k':[2,3],'w':[1,1.5,1]},{'k':[2,3],'p':[3]},{'k':[2,3],'p':[0.0]}]:
        try:Model(**kwargs)
        except (ValueError,TypeError):bad_model+=1
        else:raise AssertionError('invalid model accepted')
    result={'status':'PASS' ,'cases':1766,'labels':['partition_dataset','distinct_target','budget','joint_target','finite_witness'],'counts':total.tolist(),'by_design':res,'invalid_inputs_rejected':bad,'invalid_models_rejected':bad_model,'compiled_direct_agreement_cases':1766}
    print(json.dumps(result,indent=2));(Path(__file__).resolve().parents[1]/'results/correctness.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
if __name__=='__main__':main()
