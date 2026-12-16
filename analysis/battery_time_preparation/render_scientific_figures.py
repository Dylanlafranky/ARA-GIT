"""Scientific SVG fallback for the canonical report after native renderer QA failed.

Keeps continuous numeric axes, unsmoothed straight sample connections, individual
cells and distributions. The canonical report still owns narrative and layout.
HTML blocks contain only SVG and accessible CSS radio controls; no scripts.
"""
from pathlib import Path
from io import StringIO
from html import escape
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DETAIL = {'input','voltage','centered','short','relax','portrait','response_times',
          'netcharge','residual','paired','pair_voltage','temperature'}
PALETTE = ['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#56B4E9']

def svg_plot(c, all_df, cell, theme, dest):
    df = all_df[all_df.cell == cell].copy() if cell else all_df.copy()
    x, y = c['encodings']['x']['field'], c['encodings']['y']['field']
    color = c['encodings'].get('color', {}).get('field')
    dark = theme == 'dark'
    ink, bg, grid = ('#e5e7eb','#171717','#454545') if dark else ('#202733','#ffffff','#d8dde3')
    colors = ['#56B4E9','#ff9b69','#4ccea9','#df94c8','#E69F00','#aaaaff'] if dark else PALETTE
    plt.rcParams.update({'svg.fonttype':'none', 'font.family':'DejaVu Sans', 'font.size':13,
                         'axes.labelcolor':ink, 'text.color':ink, 'xtick.color':ink,
                         'ytick.color':ink, 'axes.edgecolor':grid, 'axes.facecolor':bg,
                         'figure.facecolor':bg, 'svg.hashsalt':c['id']+str(cell)+theme})
    fig, ax = plt.subplots(figsize=(10,4.6), layout='constrained')
    ax.spines[['top','right']].set_visible(False)
    ax.grid(alpha=.5, color=grid, linewidth=.6)
    ax.set_axisbelow(True)
    if c['type'] == 'boxPlot':
        cats = list(df[x].unique())
        values = [df.loc[df[x]==v,y].to_numpy() for v in cats]
        bp = ax.boxplot(values, vert=False, tick_labels=cats, patch_artist=True,
                        showfliers=False, medianprops={'color':ink,'linewidth':1.5})
        for b in bp['boxes']: b.set(facecolor=colors[0],alpha=.28)
        for k in ['whiskers','caps']:
            for line in bp[k]: line.set(color=ink)
        rng=np.random.default_rng(20260906)
        for i,v in enumerate(values):
            ax.scatter(v,i+1+rng.uniform(-.16,.16,len(v)),s=11,color=colors[0],alpha=.45,zorder=3)
        ax.set_xlabel(c['yAxisTitle']); ax.set_ylabel('')
        if c['id']=='calibration':
            ax.set_yticks([1,2,3],['10 ms vs source 10 ms','1 s vs source 1 s','100 ms vs source 1 s\n(post-observation audit)'])
        ax.set_title('Boxes: median and middle 50%; dots: every episode',loc='left',fontsize=10,color=ink)
    elif c['type']=='bar':
        cats=list(df[x].unique()); bottom=np.zeros(len(cats))
        for j,grp in enumerate(df[color].unique()):
            a=df[df[color]==grp].set_index(x)[y].reindex(cats,fill_value=0).to_numpy()
            ax.bar(cats,a,bottom=bottom,label=grp,color=colors[j],width=.6)
            for i,v in enumerate(a):
                ax.text(i,bottom[i]+v/2,str(int(v)),ha='center',va='center',color='white',fontsize=12)
            bottom+=a
        ax.set_ylim(0,155); ax.set_ylabel(c['yAxisTitle']); ax.set_xlabel(c['xAxisTitle'])
        ax.legend(loc='upper center',ncol=2,frameon=False,fontsize=10)
    else:
        groups=list(df[color].unique()) if color else [None]
        if c['id']=='portrait':
            d=df.sort_values('seq')
            ax.plot(d[x],d[y],color=ink,alpha=.32,linewidth=1)
            for k in [5,12,22,34,44,55]:
                p,q=d.iloc[k],d.iloc[k+1]
                ax.annotate('',xy=(q[x],q[y]),xytext=(p[x],p[y]),
                            arrowprops={'arrowstyle':'->','color':ink,'lw':1.2})
        for j,grp in enumerate(groups):
            d=df[df[color]==grp] if color else df
            # Preserve acquisition order for the portrait; numeric order for time plots.
            d=d.sort_values('seq' if c['id']=='portrait' else x)
            if c['type']=='scatter':
                ax.scatter(d[x],d[y],s=24,alpha=.8,color=colors[j],label=grp)
            else:
                ax.plot(d[x],d[y],marker='o',markersize=3,linewidth=1.2,
                        color=colors[j%len(colors)],label=grp,
                        linestyle='--' if (grp=='Latest' or j>=4) else '-')
        if c['id']=='portrait':
            for seq in [0,9,18,27,38,49,60]:
                r=df[df.seq==seq].iloc[0]
                offset={0:(20,35),27:(20,10),60:(20,-25)}.get(seq,(5,6))
                ax.annotate(f'{r.nominal_s:g}s',(r[x],r[y]),xytext=offset,textcoords='offset points',fontsize=10,
                            arrowprops={'arrowstyle':'-','color':ink,'lw':.6} if seq in {0,27,60} else None)
        if color:
            ax.legend(loc='upper center',bbox_to_anchor=(.5,1.17),ncol=min(len(groups),3),frameon=False,fontsize=10)
        ax.set_xlabel(c['xAxisTitle']); ax.set_ylabel(c['yAxisTitle'])
        # Common limits across the cell tabs, based on all displayed values.
        xmin,xmax=float(all_df[x].min()),float(all_df[x].max())
        ymin,ymax=float(all_df[y].min()),float(all_df[y].max())
        xp=max((xmax-xmin)*.025,.01); yp=max((ymax-ymin)*.1,.0001)
        ax.set_xlim(xmin-xp,xmax+xp); ax.set_ylim(ymin-yp,ymax+yp)
        if c['id'].startswith('history_'):
            ax.set_xlim(-10,610);ax.set_ylim(18,44)
        if c['id']=='normalized':
            ax.set_ylim(0,2);ax.set_yticks([0,.5,1,1.5,2])
        for ref in c.get('referenceLines',[]):
            ax.axhline(ref['value'],linestyle=':',color=ink,alpha=.6,linewidth=1)
        if c['id'] in {'input','voltage','centered','short'}:
            for boundary in [10,20,30,90,150]:
                if boundary < xmax: ax.axvline(boundary,color=grid,linestyle=':',linewidth=.7)
            ax.set_xticks([0,10,20,30] if c['id']=='short' else [0,30,60,90,120,150,180,210])
        if c['id'] in {'centered','short','relax','residual','netcharge','paired'}:
            ax.axhline(0,color=grid,linewidth=.7)
        if c['id']=='temperature':
            bad=df[df.reason!='eligible']
            ax.scatter(bad[x],bad[y],s=70,marker='x',color=ink,linewidth=1.4,label='Excluded')
            ax.legend(loc='upper center',bbox_to_anchor=(.5,1.17),ncol=3,frameon=False,fontsize=10)
        if cell:
            ax.text(1,1.02,cell,transform=ax.transAxes,ha='right',va='bottom',fontsize=11,fontweight='bold')
    buf=StringIO();fig.savefig(buf,format='svg',metadata={'Date':None});plt.close(fig)
    svg=buf.getvalue();svg=svg[svg.index('<svg'):]
    svg=re.sub(r'width="[^"]+" height="[^"]+"','width="100%"',svg,count=1)
    dest.write_text(svg,encoding='utf-8')
    return svg

def replace_charts(artifact, root):
    """Preserve canonical sources/data/narrative; replace failed chart blocks only."""
    out=root/'figures';out.mkdir(exist_ok=True)
    charts={c['id']:c for c in artifact['manifest']['charts']}
    count=0
    for block in artifact['manifest']['blocks']:
        if block['type']!='chart':continue
        # Categorical counts passed native visual QA and retain their source menu.
        if block['chartId']=='quality_counts':continue
        c=charts[block['chartId']];df=pd.DataFrame(artifact['snapshot']['datasets'][c['dataset']])
        cells=sorted(df.cell.unique()) if c['id'] in DETAIL else [None]
        style='''<style>:root{color-scheme:light dark;--bg:#fff;--ink:#202733;--border:#aab4c0;--accent:#0072b2}body{font:14px/1.5 system-ui,sans-serif;color:var(--ink)}h3{font-size:17px;margin:0 0 12px}.figure{background:var(--bg);border-radius:8px;padding:8px}.control{display:inline-block;margin:0 8px 8px 0;padding:4px 7px;border:1px solid var(--border);border-radius:5px;cursor:pointer}input{margin:0 4px 0 0;accent-color:var(--accent)}input:focus-visible+label{outline:2px solid var(--accent)}.panel{display:none}.plot-dark{display:none}.caption{font-size:12px;margin:5px 0;color:var(--ink)}svg{display:block;width:100%;height:auto}@media(prefers-color-scheme:dark){:root{--bg:#171717;--ink:#e5e7eb;--border:#626b78;--accent:#56b4e9}.plot-light{display:none}.plot-dark{display:block}}@media print{.control{display:none}.panel{display:block!important}.plot-light{display:block!important}.plot-dark{display:none!important}}</style>'''
        style += '<style>:root{--grid:#d8dde3;--c0:#0072B2;--c1:#D55E00;--c2:#009E73;--c3:#CC79A7;--c4:#E69F00;--c5:#56B4E9}@media(prefers-color-scheme:dark){:root{--grid:#454545;--c0:#56B4E9;--c1:#ff9b69;--c2:#4ccea9;--c3:#df94c8;--c4:#E69F00;--c5:#aaaaff}}.plot-light{display:block!important}</style>'
        style += '<style>svg text{font-family:system-ui,sans-serif!important}body{overflow-x:hidden}</style>'
        parts=[style,f'<div class="figure"><h3>{escape(c["title"])}</h3>']
        if len(cells)>1:
            for i,cell in enumerate(cells):
                parts.append(f'<input type="radio" name="cell" id="cell{i}" {"checked" if i==0 else ""}><label class="control" for="cell{i}">{cell}</label>')
            parts.append('<style>'+''.join(f'#cell{i}:checked ~ .panels .p{i}{{display:block}}' for i in range(len(cells)))+'</style>')
        else: parts.append('<style>.panel{display:block}</style>')
        parts.append('<div class="panels">')
        for i,cell in enumerate(cells):
            parts.append(f'<div class="panel p{i}">')
            for theme in ['light','dark']:
                name=f'{c["id"]}_{cell or "cohort"}_{theme}.svg'
                svg=svg_plot(c,df,cell,theme,out/name)
                if theme=='light':
                    # One theme-aware vector per view keeps the portable payload
                    # bounded, while separate light/dark exports remain available.
                    for literal,variable in [('#ffffff','--bg'),('#202733','--ink'),('#d8dde3','--grid')]+[(v.lower(),f'--c{j}') for j,v in enumerate(PALETTE)]:
                        svg=svg.replace(literal,f'var({variable})')
                    parts.append(f'<div class="plot-light">{svg}</div>')
                count+=1
            parts.append('</div>')
        parts.append('</div><p class="caption">Descriptive development data. ')
        parts.append('Cell controls apply to this figure only; axes are shared across its cell views. ' if len(cells)>1 else '')
        parts.append('Source: Luh–Blank v2, six-cell pulse calibration. ')
        if c['type']=='boxPlot':
            parts.append('Whiskers reach the most extreme observations within 1.5 interquartile ranges of the box; every observation is also shown as a dot.')
        elif c['type']=='scatter':
            parts.append('Each dot is one recorded sample or episode; connecting lines in the phase portrait follow acquisition order.')
        else:
            parts.append('Lines join recorded samples without smoothing; elapsed-time axes are numeric.')
        parts.append('</p></div>')
        block.clear();block.update({'id':c['id']+'_scientific_figure','type':'html','body':''.join(parts),'sourceId':'calibration','layout':'full'})
    artifact['manifest']['charts']=[charts['quality_counts']]
    artifact['manifest']['filters']=[]
    artifact['snapshot']['datasets']={k:v for k,v in artifact['snapshot']['datasets'].items() if k in {'quality_counts','overview','cohort'}}
    return {'figure_groups':len(charts),'svg_files':count,'fallback_reason':'Native line renderer treated unequal numeric times as categories; report cell selector absent; native boxPlot did not aggregate repeated labels. Scientific SVGs in canonical HTML blocks preserve numeric spacing, complete per-cell views and distributions.'}
