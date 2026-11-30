"""Generate aggregate tables and editable figures from the recorded results."""
from pathlib import Path
import argparse, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results';F=ROOT/'figures';F.mkdir(exist_ok=True)
read=lambda n:json.loads((R/n).read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.labelsize':9,'axes.titlesize':10,'legend.fontsize':8,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.18,'svg.hashsalt':'pareto-audit-independent-v1'})

def save(fig,name):
    for ext in ['svg','png','tiff']:
        kwargs={'dpi':1000} if ext in ['png','tiff'] else {}
        if ext=='tiff':kwargs['pil_kwargs']={'compression':'tiff_lzw'}
        if ext=='svg':kwargs['metadata']={'Date':None}
        fig.savefig(F/f'{name}.{ext}',**kwargs)
    plt.close(fig)

def main(numeric_only=False):
    real=read('real.json');main=read('synthetic_main.json');comp=pd.DataFrame(read('comparators.json'));joint=pd.DataFrame(read('joint.json'));sens=read('sensitivity.json')
    tables=R/'tables';tables.mkdir(exist_ok=True)
    # Full curves remain in JSON. Flat CSV: one row for every case/budget; no original-row identifiers.
    for key,records in [('real',real),('synthetic',main),('heterogeneous',read('heterogeneous.json')),('sensitivity',sens),('stress',read('stress.json')+read('large_antichain.json'))]:
        rr=[];cc=[]
        for a in records:
            rr.append({k:v for k,v in a.items() if k not in ['curves','exit_hist','entry_hist']});rr[-1]['infinite_exit_rows']=a['exit_hist'].get('inf',0);rr[-1]['infinite_entry_rows']=a['entry_hist'].get('inf',0)
            for b,ne,po,ner,por in a['curves']:cc.append(dict(case=a['case'],budget=b,total_weight=a['total_weight'],necessary_distinct=ne,possible_distinct=po,necessary_rows=ner,possible_rows=por))
        pd.DataFrame(rr).to_csv(tables/f'{key}_cases.csv',index=False,lineterminator='\n');pd.DataFrame(cc).to_csv(tables/f'{key}_curves.csv',index=False,lineterminator='\n')
    comp.to_csv(tables/'comparator_cases.csv',index=False,lineterminator='\n');joint.to_csv(tables/'joint_cases.csv',index=False,lineterminator='\n')
    js=[]
    for t,g in joint.groupby('size'):
        js.append(dict(targets=int(t),cases=len(g),all_individually_feasible=int(g.individual_all_feasible.sum()),joint_feasible=int(g.joint_feasible.sum()),individual_feasible_joint_infeasible=int((g.individual_all_feasible&~g.joint_feasible).sum()),union_admissible_joint_infeasible=int((g.union_admissible&~g.joint_feasible).sum()),additional_cuts_joint_feasible=int((g.joint_feasible&(g.extra_cuts>0)).sum()),additional_cuts_any=int((g.extra_cuts>0).sum())))
    pd.DataFrame(js).to_csv(tables/'joint_summary.csv',index=False,lineterminator='\n')
    sy=[]
    for a in main:
        row={k:a[k] for k in ['case','m','K_scalar','n','distribution','rep','u','f','frontier_rows']};b3=a['curves'][3];row.update(necessary3=b3[3],possible3=b3[4],fragile_fraction3=1-b3[3]/a['frontier_rows'],possible_gain_fraction3=(b3[4]-a['frontier_rows'])/a['n'],empty_necessary3=int(b3[3]==0));sy.append(row)
    s=pd.DataFrame(sy);s.to_csv(tables/'synthetic_budget3.csv',index=False,lineterminator='\n')
    g=s.groupby(['m','K_scalar','n','distribution']);summary=g.agg(replicates=('case','size'),median_frontier=('frontier_rows','median'),median_fragile_fraction=('fragile_fraction3','median'),median_possible_gain_fraction=('possible_gain_fraction3','median'),empty_necessary=('empty_necessary3','sum')).reset_index();summary.to_csv(tables/'synthetic_cell_summary.csv',index=False,lineterminator='\n')
    h=pd.DataFrame([dict(case=a['case'],m=a['m'],K=str(a['K']),n=a['n'],distribution=a['distribution'],rep=a['rep'],frontier_rows=a['frontier_rows'],necessary3=a['curves'][3][3],possible3=a['curves'][3][4],fragile_fraction3=1-a['curves'][3][3]/a['frontier_rows'],empty_necessary3=int(a['curves'][3][3]==0)) for a in read('heterogeneous.json')]);h.to_csv(tables/'heterogeneous_budget3.csv',index=False,lineterminator='\n')
    if numeric_only:
        print("Generated aggregate CSV tables.")
        return
    # Figure 1: comparable axes are fraction of rows; budgets as fraction of declared cut universe.
    fig,ax=plt.subplots(1,3,figsize=(7.2,2.95),sharey=True,layout='constrained')
    for a,r,t in zip(ax,[real[1],real[3],real[-1]],['Wine (10 bins)','Stack loss (10 requested)','Diamonds (mixed, 10 bins)']):
        x=np.array(r['curves']);B=x[:,0]/r['total_weight'];ne=x[:,3]/r['n'];po=x[:,4]/r['n'];a.fill_between(B,ne,po,color='#b8c6d8',alpha=.55,step='post');a.step(B,ne,where='post',color='#264b74',lw=1.7,label='Necessary');a.step(B,po,where='post',color='#ae591d',lw=1.7,label='Possible');a.set(title=t,xlabel='Budget / total cut cost',xlim=(0,1),ylim=(-.02,1.02));a.set_xticks([0,.5,1])
    ax[0].set_ylabel('Fraction of original rows');handles,labels=ax[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside upper center',ncol=2,frameon=False);save(fig,'01_exact_envelopes')
    # Figure 2: errors of restricted families, not uncertainty intervals.
    fig,axs=plt.subplots(1,2,figsize=(7.1,2.65),layout='constrained')
    q=comp[comp.case=='diamonds_10'];labels={'uniform_scan':'Uniform scan','restricted_grid':'Restricted grid'}
    for a,metric,title in zip(axs,['missed_possible','spurious_necessary'],['Missed possible members','Spurious necessary members']):
        for k,fmt in [('uniform_scan','o-'),('restricted_grid','s--')]:
            v=q[q.method==k].sort_values('budget');a.plot(v.budget,v[metric],fmt,ms=3,lw=1.4,label=labels[k])
        a.set(title=title,xlabel='Deletion budget',ylabel='Original rows',ylim=(0,None));a.legend(frameon=False)
    save(fig,'02_comparator_errors')
    # Figure 3: distribution across fixed synthetic cells, at common absolute B=3.
    fig,axs=plt.subplots(1,2,figsize=(7.0,2.7),layout='constrained')
    vals=[s[s.m==m].fragile_fraction3.to_numpy() for m in [2,5,10]];axs[0].boxplot(vals,tick_labels=['2','5','10'],showfliers=True,medianprops={'color':'#ae591d','linewidth':1.6});axs[0].set(xlabel='Number of criteria',ylabel='Fraction of baseline frontier\nthat can exit at B = 3',ylim=(-.03,1.03))
    bars=s.groupby('m').empty_necessary3.mean();axs[1].bar([str(i) for i in bars.index],bars.values,color='#637b98',width=.62);axs[1].set(xlabel='Number of criteria',ylabel='Fraction of instances with\nempty necessary frontier',ylim=(0,.5))
    for i,v in enumerate(bars):axs[1].text(i,v+.018,f'{100*v:.1f}%',ha='center',fontsize=9)
    save(fig,'03_synthetic_fragility')
    # Figure 4: subset conditional on all singleton entries feasible.
    fig,ax=plt.subplots(figsize=(4.9,2.75),layout='constrained');den=np.array([v['all_individually_feasible'] for v in js]);bad=np.array([v['individual_feasible_joint_infeasible'] for v in js]);good=den-bad;x=np.arange(2);ax.bar(x,good/den,color='#637b98',label='Jointly feasible');ax.bar(x,bad/den,bottom=good/den,color='#b75a3c',label='Jointly infeasible');ax.set(xticks=x,xticklabels=['Pairs','Triples'],ylabel='Fraction of individually feasible sets',ylim=(0,1.03));ax.legend(loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,frameon=False,labelcolor='black');
    for i,(a,b) in enumerate(zip(bad,den)):ax.text(i,1-a/b/2,f'{a}/{b}',ha='center',va='center',color='white',weight='bold')
    save(fig,'04_joint_feasibility')
    # Heterogeneous domains: preserve all 120 cases; show distributions under each margin shape.

    fig,axs=plt.subplots(1,2,figsize=(7,2.7),layout='constrained');d=['uniform','skewed'];x=np.arange(3);width=.32
    for i,dist in enumerate(d):
        g=h[h.distribution==dist].groupby('m').empty_necessary3.mean();axs[0].bar(x+(i-.5)*width,g.values,width=width,label=dist.capitalize())
    axs[0].set(xticks=x,xticklabels=['3','5','7'],xlabel='Number of criteria',ylabel='Fraction with empty necessary set',ylim=(0,1));axs[0].legend(frameon=False)
    groups=[h[(h.m==m)&(h.distribution==dist)].fragile_fraction3.to_numpy() for m in [3,5,7] for dist in d];axs[1].boxplot(groups,tick_labels=['3 U','3 S','5 U','5 S','7 U','7 S'],showfliers=True,medianprops={'linewidth':1.5});axs[1].set(xlabel='Dimension and margin shape',ylabel='Fraction of original frontier\nthat can exit at B = 3',ylim=(-.03,1.03));save(fig,'05_heterogeneous_fragility')
    print('Generated aggregate CSVs and five figures in SVG, PNG and TIFF (1000 dpi for raster).')
if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--numeric-only', action='store_true', help='Regenerate tables without rendering figures.')
    main(parser.parse_args().numeric_only)
