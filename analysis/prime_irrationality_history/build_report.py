"""Build a local report and standalone scientific figures from completed T477 results."""
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE=Path(__file__).resolve().parent
OUT=HERE/'results'

def main():
    data=json.loads((OUT/'report_data.json').read_text())
    data['audit']=json.loads((OUT/'independent_validation.json').read_text())
    assert data['summary']['all_checks_pass'] and data['audit']['all_pass']
    data['protocol']=(HERE/'FROZEN_PROTOCOL_T477.md').read_text(encoding='utf-8')
    data['postrecord']=(HERE/'POST_TEST_RECORD.md').read_text(encoding='utf-8')
    permutations=json.loads((OUT/'permutations.json').read_text())
    data['permutation_examples']={h:p[0] for h,p in permutations.items()}
    template=(HERE/'report.template.html').read_text(encoding='utf-8')
    assert template.count('/*__DATA__*/')==1
    html=template.replace('/*__DATA__*/',json.dumps(data,allow_nan=False).replace('</','<\\/'))
    (HERE/'report.html').write_text(html,encoding='utf-8')
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,
                         'svg.fonttype':'none'})
    paths=[p for p in data['paths'] if p['H']==512]
    fig,axes=plt.subplots(1,2,figsize=(13,5.3),layout='constrained')
    ax=axes[0]
    for p in paths:
        a,s=p['intact'],p['shuffled_example']
        ax.plot([a['x_p'],s['x_p']],[a['x_r'],s['x_r']],color='#d0d5d9',lw=.7,zorder=0)
    ax.scatter([p['intact']['x_p'] for p in paths],[p['intact']['x_r'] for p in paths],s=28,label='Intact',color='#236799')
    ax.scatter([p['shuffled_example']['x_p'] for p in paths],[p['shuffled_example']['x_r'] for p in paths],s=30,marker='x',label='Shuffle 1',color='#a65c15')
    for q,offset in [(3,(12,-27)),(821,(-95,25)),(63241,(-110,17))]:
        p=next(p for p in paths if p['q']==q)
        ax.annotate(f'q={q:,}',(p['intact']['x_p'],p['intact']['x_r']),xytext=offset,textcoords='offset points',arrowprops={'arrowstyle':'-','lw':.6})
    ax.axhline(1,color='#89949c',ls='--',lw=.7);ax.axvline(1,color='#89949c',ls='--',lw=.7)
    ax.set(xlim=(-.04,2.04),ylim=(-.04,2.06),xlabel='x_P: reused / finite → resolving / open',ylabel='x_R: low → unresolved history residual',title='History plane · each q retained')
    ax.legend(loc='center left',frameon=False)
    ax=axes[1];qs=[p['q'] for p in paths]
    ax.semilogx(qs,[p['intact']['x_r'] for p in paths],'-o',ms=3,label='Intact history',color='#236799')
    ax.semilogx(qs,[p['shuffled_example']['x_r'] for p in paths],'--',label='Shuffle 1',color='#a65c15')
    ax.semilogx(qs[1:],[min(2,2*p['intact']['persistence_ratio']) for p in paths[1:]],'-',label='Persistence (scaled)',color='#397951')
    ax.set(ylim=(-.04,2.06),xlabel='Fixed child gate q (log scale)',ylabel='0–2 residual display',title='Scale and predictor coverage');ax.legend(frameon=False)
    fig.suptitle('T477 · derived prime-child histories · 512 opened parent events',fontsize=15)
    fig.supxlabel('Native A=2(p mod q)/q. Prime-event order, not physical time. q=2 is constant and excluded from skill comparisons.',fontsize=10)
    fig.savefig(HERE/'overview.svg');fig.savefig(HERE/'overview.png',dpi=140);plt.close(fig)
    fig,axes=plt.subplots(3,2,figsize=(12,9),layout='constrained')
    for i,q in enumerate((3,821,63241)):
        p=next(p for p in paths if p['q']==q);lags=np.arange(1,len(p['rho'])+1)
        for j,(key,skey,label) in enumerate([('rho','shuffled_rho','Coherence ρ'),('miss','shuffled_miss','Return miss d')]):
            ax=axes[i,j];ax.plot(lags,p[key],label='Intact',color='#236799');ax.plot(lags,p[skey],'--',label='Shuffle 1',color='#a65c15',lw=1)
            ax.set(xlim=(1,128),ylim=(-.02,1.02),ylabel=label,title=f'q={q:,} · {label}',xlabel='Lag in prime events');ax.legend(frameon=False,fontsize=9)
    fig.suptitle('T477 · complete available closure histories · illustrative post-run selections',fontsize=14)
    fig.supxlabel('A return needs high coherence and low miss together. A finite set of addresses need not repeat periodically at prime-sampled events.',fontsize=10)
    fig.savefig(HERE/'closure_examples.svg');fig.savefig(HERE/'closure_examples.png',dpi=140);plt.close(fig)
    manifest={str(p.relative_to(HERE)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(HERE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='artifact_manifest.json'}
    (HERE/'artifact_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({'html_bytes':len(html.encode()),'paths':len(data['paths']),'audit_checks':len(data['audit']['checks']),
                      'figures':['overview.svg','closure_examples.svg']}))

if __name__=='__main__':main()
