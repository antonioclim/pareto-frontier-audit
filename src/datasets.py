"""Offline, package-distributed non-personal benchmark data; no raw redistribution."""
from importlib import metadata
from pathlib import Path
import hashlib, math
import numpy as np
import pandas as pd
from sklearn.datasets import load_wine
from statsmodels.datasets import stackloss

def digest(data): return hashlib.sha256(data).hexdigest()
def canonical(df): return df.to_csv(index=False,lineterminator='\n').encode('utf-8')
def quantile(X,K):
    n=len(X); cols=[]; cuts=[]; kept=[]
    for j,col in enumerate(X.T):
        thresholds=np.unique(np.sort(col)[[math.ceil(i*n/K)-1 for i in range(1,K)]])
        thresholds=thresholds[thresholds<col.max()]
        if not len(thresholds):continue
        cols.append(1+np.searchsorted(thresholds,col,side='left'));cuts.append(thresholds.tolist());kept.append(j)
    return np.column_stack(cols),[len(t)+1 for t in cuts],cuts,kept

def cases():
    W=load_wine();cols=['alcohol','malic_acid','magnesium','total_phenols','color_intensity'];wine=pd.DataFrame(W.data[:,[W.feature_names.index(c) for c in cols]],columns=cols)
    stack=stackloss.load_pandas().data[['STACKLOSS','AIRFLOW','WATERTEMP','ACIDCONC']]
    path=Path(metadata.distribution('plotnine').locate_file('plotnine/data/diamonds.csv'))
    dia=pd.read_csv(path)[['cut','color','clarity','carat','price']]
    assert wine.shape==(178,5) and stack.shape==(21,4) and dia.shape==(53940,5)
    assert not any(x.isna().any().any() for x in [wine,stack,dia])
    orders={'cut':['Fair','Good','Very Good','Premium','Ideal'],'color':list('JIHGFED'),'clarity':['I1','SI2','SI1','VS2','VS1','VVS2','VVS1','IF']}
    native=np.column_stack([dia[c].map({v:i+1 for i,v in enumerate(order)}).to_numpy() for c,order in orders.items()]).astype(np.int64)
    assert np.all(native>=1) and np.all(native<=np.array([5,7,8]))
    meta={'sources':{'wine':{'n':len(wine),'package':'scikit-learn','version':metadata.version('scikit-learn'),'doi':'10.24432/C5PC7J','selected_csv_sha256':digest(canonical(wine)),'source_status':'bundled loader; no byte comparison to UCI original'},'stackloss':{'n':len(stack),'package':'statsmodels','version':metadata.version('statsmodels'),'url':'https://www.statsmodels.org/stable/datasets/generated/stackloss.html','selected_csv_sha256':digest(canonical(stack)),'source_status':'bundled loader; source documentation declares public domain'},'diamonds':{'n':len(dia),'package':'plotnine','version':metadata.version('plotnine'),'url':'https://ggplot2.tidyverse.org/reference/diamonds.html','raw_csv_sha256':digest(path.read_bytes()),'selected_csv_sha256':digest(canonical(dia)),'source_status':'bundled CSV; no raw or row-level derived redistribution; no asserted data-specific licence'}},'panels':{}}
    result=[]
    def add(name,X,k,cols,signs,thresholds,source,representation):
        X=np.asarray(X,dtype=np.int64);assert len(cols)==len(k)==X.shape[1];assert np.all(X>=1) and np.all(X<=np.asarray(k))
        result.append((name,X,k));meta['panels'][name]={'source':source,'representation':representation,'n':len(X),'K':list(map(int,k)),'columns':cols,'directions':signs,'thresholds_on_oriented_values':thresholds,'ordinal_matrix_sha256':digest(canonical(pd.DataFrame(X,columns=cols)))}
    for K in [5,10]:
        q,k,t,j=quantile(wine.to_numpy(),K);add(f'wine_{K}',q,k,[cols[i] for i in j],[1]*len(j),t,'wine',f'empirical quantile ranks, requested {K}')
    for K in [5,10]:
        signs=[-1,1,-1,1];q,k,t,j=quantile(stack.to_numpy()*signs,K);add(f'stackloss_{K}',q,k,[stack.columns[i] for i in j],[signs[i] for i in j],t,'stackloss',f'empirical quantile ranks, requested {K}')
    add('diamonds_native',native,[5,7,8],list(orders),[1]*3,[None]*3,'diamonds','native grades only')
    meta['native_grade_orders']=orders
    for K in [5,10]:
        q,k,t,j=quantile(dia[['carat','price']].to_numpy()*[1,-1],K);add(f'diamonds_{K}',np.column_stack([native,q]),[5,7,8]+k,list(orders)+[['carat','price'][i] for i in j],[1]*3+[[1,-1][i] for i in j],[None]*3+t,'diamonds',f'native grades + empirical quantile ranks, requested {K}')
    return result,meta
