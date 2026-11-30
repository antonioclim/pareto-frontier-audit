"""Paired comparison within the same Numba/JIT runtime, same exact semantics."""
from benchmark import *
from pareto import direct_core
try:
    import resource
except ImportError:
    resource=None

def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    designs=list(it.product([2,5,10],[3,5,10],[100,300,1000,3000],['independent','negative','positive'],range(10)));seeds=np.random.SeedSequence(20261201).spawn(len(designs)+3)
    all_cases,_=empirical_cases();cases=[all_cases[i] for i in [1,2,6]]
    for m in [2,5,10]:
        i=designs.index((m,10,1000,'independent',0));cases.append((f'syn_{m}_10_1000_independent_0',synth(1000,m,10,0,seeds[i]),[10]*m))
    rows=[]
    for name,x,k in cases:
        model=Model(k);u,inv,mul,f,S=model.prepare(x);weight=np.diff(model.wp,axis=1,prepend=0);protect=np.diff(model.pp,axis=1,prepend=0)>0
        ref=exact_core(u,S,f,model.k,model.r,model.wp,model.pp)[:2];direct=direct_core(u,S,f,model.k,model.r,weight,protect);assert all(np.array_equal(a,b) for a,b in zip(ref,direct))
        for rep in range(5):
            funcs=[('prefix',lambda:exact_core(u,S,f,model.k,model.r,model.wp,model.pp)),('direct',lambda:direct_core(u,S,f,model.k,model.r,weight,protect))]; funcs=funcs if rep%2==0 else funcs[::-1]
            vals={}
            for label,fun in funcs:
                a=time.perf_counter();result=fun();b=time.perf_counter();vals[label]=b-a;assert all(np.array_equal(a,b) for a,b in zip(ref,result[:2]))
            rows.append(dict(case=name,rep=rep,u=len(u),f=len(S),**vals))
    write('timing_fair.json',{'rows':rows,'maxrss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if resource else None})
if __name__=='__main__':main()
