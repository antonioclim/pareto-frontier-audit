"""Independent post-design empirical validation via dense upper-orthant counts.
No skyline pruning or cut-set certificates in the oracle itself.
"""
from itertools import combinations
from pathlib import Path
import json
import numpy as np
from datasets import cases
ROOT = Path(__file__).resolve().parents[1]
def dense_membership(x,k,removed,counts0):
    z=[]; shape=[]
    for j,kj in enumerate(k):
        deleted=[c for axis,c in removed if axis==j]
        levels=np.array([v-sum(c<v for c in deleted)-1 for v in range(1,kj+1)],dtype=np.int64)
        z.append(levels[x[:,j]-1]); shape.append(kj-len(deleted))
    shape=tuple(shape); idx=np.ravel_multi_index(tuple(z),shape)
    counts=np.bincount(idx,weights=counts0,minlength=int(np.prod(shape))).astype(np.int64).reshape(shape)
    upper=counts.copy()
    for j in range(len(shape)):
        upper=np.flip(np.cumsum(np.flip(upper,axis=j),axis=j),axis=j)
    # Every row in the upper orthant except ties is a strict dominator.
    return upper.ravel()[idx]==counts.ravel()[idx]
def run_case(x,k):
    orig=x
    x,inv,counts0=np.unique(x,axis=0,return_inverse=True,return_counts=True)
    cuts=[(j,c) for j,kj in enumerate(k) for c in range(1,kj)]
    necessary=np.ones(len(x),dtype=bool); possible=np.zeros(len(x),dtype=bool)
    lo,hi,count=len(orig),0,0; summaries=[]; masks=[]
    for b in range(4):
        for d in combinations(cuts,b):
            if any(sum(axis==j for axis,_ in d)>kj-2 for j,kj in enumerate(k)):continue
            f=dense_membership(x,k,d,counts0); necessary &= f; possible |= f
            n=int(counts0[f].sum()); lo,hi,count=min(lo,n),max(hi,n),count+1
        summaries.append(dict(budget=b,maps=count,necessary=int(counts0[necessary].sum()),possible=int(counts0[possible].sum()),minimum=lo,maximum=hi))
        masks.append((necessary[inv],possible[inv]))
    return summaries,masks
def main():
    if not __debug__:
        raise SystemExit('Run without -O: validation uses assertions.')
    from pareto import Model
    panels,provenance=cases()
    assert provenance==json.loads((ROOT/'data/EXPECTED_SOURCE_FINGERPRINTS.json').read_text())
    old=json.loads((ROOT/'results/comparators.json').read_text()); records=[]
    for name,x,k in panels:
        summaries,masks=run_case(x,k)
        u,inv,mul,f,S,out,ent,win,heights=Model(k).solve(x)
        for s,(nm,pm) in zip(summaries,masks):
            b=s['budget']
            assert np.array_equal(nm,(out>b)[inv]),(name,b,'necessary')
            assert np.array_equal(pm,(ent<=b)[inv]),(name,b,'possible')
            row=next(r for r in old if r['case']==name and r['budget']==b and r['method']=='oracle')
            assert (s['maps'],s['minimum'],s['maximum'])==(row['scenarios'],row['minimum'],row['maximum'])
        records.append(dict(case=name,rows=len(x),domains=list(map(int,k)),budgets=summaries))
        print(name,summaries[-1],flush=True)
    result=dict(status='PASS',panels=records,maps=sum(r['budgets'][-1]['maps'] for r in records),exact_membership_comparisons=2*4*sum(len(x) for _,x,_ in panels),method='dense suffix counts over all profiles with exact row multiplicities; no maximal-challenger pruning')
    (ROOT/'results/dense_oracle.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('PASS',result['maps'],result['exact_membership_comparisons'],flush=True)
if __name__=='__main__':main()
