"""Exact ordinal coarsening audit. Zero-based cut IDs, one-based ordinal categories."""
from collections import deque
import numpy as np
from numba import njit
INF=np.int64(2**60)
@njit(cache=True)
def membership(X,S):
    F=np.ones(len(X),np.bool_)
    for i in range(len(X)):
        for h in range(len(S)):
            strict=False;ok=True
            for j in range(X.shape[1]):
                if S[h,j]<X[i,j]:ok=False;break
                if S[h,j]>X[i,j]:strict=True
            if ok and strict:F[i]=False;break
    return F
@njit(cache=True)
def exact_core(X,S,f,k,r,wp,pp):
    n,m=X.shape;out=np.zeros(n,np.int64);ent=np.zeros(n,np.int64);win=np.full(n,-1,np.int64);heights=X.copy()
    for i in range(n):
        if f[i]:
            best=INF
            for h in range(len(S)):
                cost=0;gain=False;ok=True
                for j in range(m):
                    a=S[h,j];b=X[i,j]
                    if a>b:gain=True
                    elif a<b:
                        if b-a>k[j]-r[j] or pp[j,b-1]-pp[j,a-1]>0:ok=False;break
                        cost+=wp[j,b-1]-wp[j,a-1]
                if ok and gain and cost<best:best=cost;win[i]=h
            out[i]=best
        else:
            for h in range(len(S)):
                ok=True
                for j in range(m):
                    if S[h,j]<X[i,j]:ok=False;break
                if ok:
                    for j in range(m):heights[i,j]=max(heights[i,j],S[h,j])
            c=0
            for j in range(m):
                a=X[i,j];b=heights[i,j]
                if b-a>k[j]-r[j] or pp[j,b-1]-pp[j,a-1]>0:c=INF;break
                c+=wp[j,b-1]-wp[j,a-1]
            ent[i]=c
    return out,ent,win,heights
class Model:
    def __init__(self,k,r=None,w=None,p=None):
        raw=np.asarray(k)
        if raw.ndim!=1 or not len(raw) or not np.isfinite(raw).all() or not np.all(raw==raw.astype(int)) or not np.all(raw>=2):raise ValueError("invalid declared categories")
        self.k=raw.astype(np.int64);self.m=len(raw);rr=np.asarray(r if r is not None else [2]*self.m)
        if not np.isfinite(rr).all() or not np.all(rr==rr.astype(int)):raise ValueError("invalid minimum retained categories")
        self.r=rr.astype(np.int64)
        if self.r.shape!=self.k.shape or not np.all(self.r>=2) or not np.all(self.r<=self.k):raise ValueError("invalid minimum retained categories")
        self.cuts=[(j,c) for j,K in enumerate(self.k) for c in range(1,K)];self.idx={c:i for i,c in enumerate(self.cuts)};self.M=len(self.cuts)
        ww=np.asarray(w if w is not None else [1]*self.M)
        if not np.isfinite(ww).all() or not np.all(ww==ww.astype(int)):raise ValueError("invalid cut costs")
        self.w=ww.astype(np.int64)
        if self.w.shape!=(self.M,) or not np.all(self.w>0) or sum(map(int,self.w))>=int(INF):raise ValueError("invalid cut costs")
        self.P=set(p if p is not None else [])
        if not all(isinstance(i,(int,np.integer)) for i in self.P) or not self.P<=set(range(self.M)):raise ValueError("invalid protected cuts")
        self.wp=np.zeros((self.m,int(max(self.k))),np.int64);self.pp=self.wp.copy()
        for j,K in enumerate(self.k):
            for c in range(1,K):
                i=self.idx[j,c];self.wp[j,c]=self.wp[j,c-1]+self.w[i];self.pp[j,c]=self.pp[j,c-1]+(i in self.P)
    def validate(self,X):
        X=np.asarray(X)
        if X.ndim!=2 or X.shape[1]!=self.m or not len(X) or not np.isfinite(X).all() or not np.all(X==X.astype(np.int64)) or not np.all(X>=1) or not np.all(X<=self.k):raise ValueError("invalid ordinal observations")
        return np.ascontiguousarray(X,dtype=np.int64)
    def sets(self,a,b):
        L=set();G=set()
        for j,(x,y) in enumerate(zip(a,b)):
            if x<y:L.update(self.idx[j,c] for c in range(x,y))
            if x>y:G.update(self.idx[j,c] for c in range(y,x))
        return L,G
    def allowed(self,D):
        return set(D)<=set(range(self.M)) and not set(D)&self.P and all(sum(self.cuts[i][0]==j for i in D)<=self.k[j]-self.r[j] for j in range(self.m))
    def cost(self,D):return sum(int(self.w[i]) for i in D)
    def project(self,X,D):
        q=np.empty_like(X)
        for j,K in enumerate(self.k):
            levels=np.r_[1,1+np.cumsum([self.idx[j,c] not in D for c in range(1,K)],dtype=np.int64)];q[:,j]=levels[X[:,j]-1]
        return q
    def prepare(self,X):
        X=self.validate(X);u,inv,mult=np.unique(X,axis=0,return_inverse=True,return_counts=True);f=membership(u,u);return u,inv,mult,f,u[f]
    def solve(self,X):
        u,inv,mult,f,S=self.prepare(X);return u,inv,mult,f,S,*exact_core(u,S,f,self.k,self.r,self.wp,self.pp)
    def rules(self,T,S):return [self.sets(a,b) for b in T for a in S]
    def closure(self,rules):
        adj=[[] for _ in range(self.M)];rem=[len(L) for L,G in rules];D=set();Q=deque();trace=[]
        def fire(i):
            for c in sorted(rules[i][1]):
                if c not in D:D.add(c);Q.append(c);trace.append((c,i))
        for i,(L,G) in enumerate(rules):
            for c in L:adj[c].append(i)
            if not L:fire(i)
        while Q:
            c=Q.popleft()
            for i in adj[c]:
                rem[i]-=1
                if not rem[i]:fire(i)
        return D,trace
    def closure_scan(self,rules):
        D=set()
        while True:
            E=D.union(*(G for L,G in rules if L<=D))
            if E==D:return D
            D=E
    def direct(self,u,S):
        O=[];E=[]
        for b in u:
            opts=[];D=set()
            for a in S:
                L,G=self.sets(a,b)
                if G and self.allowed(L):opts.append(self.cost(L))
                if not L:D|=G
            O.append(min(opts,default=int(INF)));E.append(self.cost(D) if self.allowed(D) else int(INF))
        return np.asarray(O),np.asarray(E)

@njit(cache=True)
def direct_core(X,S,f,k,r,weights,protected):
    # Same candidate set and target pruning; explicit cut loops, no prefix sums.
    n,m=X.shape;O=np.zeros(n,np.int64);E=np.zeros(n,np.int64)
    for i in range(n):
        if f[i]:
            best=INF
            for a in S:
                cost=0;ok=True;gain=False
                for j in range(m):
                    lo=a[j];hi=X[i,j]
                    if lo>hi:gain=True
                    elif lo<hi:
                        if hi-lo>k[j]-r[j]:ok=False;break
                        for c in range(lo,hi):
                            if protected[j,c]:ok=False;break
                            cost+=weights[j,c]
                        if not ok:break
                if ok and gain and cost<best:best=cost
            O[i]=best
        else:
            h=X[i].copy()
            for a in S:
                ok=True
                for j in range(m):
                    if a[j]<X[i,j]:ok=False;break
                if ok:
                    for j in range(m):h[j]=max(h[j],a[j])
            cost=0;ok=True
            for j in range(m):
                if h[j]-X[i,j]>k[j]-r[j]:ok=False;break
                for c in range(X[i,j],h[j]):
                    if protected[j,c]:ok=False;break
                    cost+=weights[j,c]
                if not ok:break
            E[i]=cost if ok else INF
    return O,E
