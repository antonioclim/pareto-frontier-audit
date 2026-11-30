from benchmark import *

def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    out=[]
    for name,X,k in empirical_cases()[0]:
        model=Model(k);u,inv,mul,f,S,O,E,W,H=model.solve(X);T=u[E<=3];rules=model.rules(T,S);D,trace=model.closure(rules);D2=model.closure_scan(rules);assert D==D2
        seen=set()
        for cut,rule in trace:
            L,G=rules[rule];assert L<=seen and cut in G and cut not in seen;seen.add(cut)
        assert seen==D and all(not L<=D or G<=D for L,G in rules)
        ok=model.allowed(D);cost=model.cost(D)
        if ok:
            q=independent_project(u,model,D);assert membership(q[E<=3],q).all()
        out.append(dict(case=name,budget=3,targets_distinct=len(T),targets_rows=int(mul[E<=3].sum()),least_closure_cut_count=len(D),least_closure_cost=cost,admissible=ok,jointly_possible_at_budget=bool(ok and cost<=3),protected_violations=sorted(set(D)&model.P),axis_cap_violations=[int(j) for j in range(model.m) if sum(model.cuts[c][0]==j for c in D)>model.k[j]-model.r[j]]))
    write('real_joint.json',out)
if __name__=='__main__':main()
