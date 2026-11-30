"""Additional diagnostic checks, fixed after the primary grid; no row-level export."""
from benchmark import *
from pareto import direct_core

def certificate_check(name,X,k):
    model=Model(k);u,inv,mul,f,S,O,E,W,H=model.solve(X);N=0;entry=0;exit=0;infinite=0
    for i,b in enumerate(u):
        if O[i]<INF:
            if f[i]:D,_=model.sets(S[W[i]],b)
            else:D=set()
            assert model.allowed(D) and model.cost(D)==O[i];q=model.project(u,D);assert not membership(q[i:i+1],q)[0];exit+=1
        else:infinite+=1
        if E[i]<INF:
            _,D=model.sets(H[i],b);assert model.allowed(D) and model.cost(D)==E[i];q=model.project(u,D);assert membership(q[i:i+1],q)[0];entry+=1
        else:infinite+=1
    return {'case':name,'distinct_profiles':len(u),'finite_exit_witnesses':exit,'finite_entry_witnesses':entry,'infinite_costs':infinite}

def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    cases,_=empirical_cases()
    write('certificate_verification.json',[certificate_check(*v) for v in cases])
    # Deliberate large antichain, not sampled from population: paired coordinate and complement.
    base=np.array(list(it.product(range(1,11),repeat=4)));X=np.column_stack([base,11-base]); rng=np.random.default_rng(20261204);X=X[rng.permutation(len(X))]
    records=[];timings=[]
    for n in [1000,3000,10000]:
        t=time.perf_counter();rec,sol,tt=summary(f'large_antichain_{n}',X[:n],Model([10]*8));t1=time.perf_counter();assert rec['f']==n and rec['u']==n
        records.append(rec);timings.append({'n':n,'prepare_s':tt[0],'prefix_s':tt[1],'whole_case_s':t1-t})
        print(n,tt,t1-t,flush=True)
    write('large_antichain.json',records);write('large_antichain_timing.json',timings)
if __name__=='__main__':main()
