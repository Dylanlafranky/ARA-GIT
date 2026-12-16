"""T475 canonical portable report with scientific SVGs and per-figure cell controls."""
from pathlib import Path
from io import StringIO
from html import escape
import json
import re
import sqlite3
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
FIG=ROOT/'figures'
FIG.mkdir(exist_ok=True)
h=pd.read_csv(OUT/'history_metrics.csv')
s=pd.read_csv(OUT/'cell_summary.csv')
waves=pd.read_csv(OUT/'waveform_states.csv')
null=pd.read_csv(OUT/'order_reference.csv')
synthetic=pd.read_csv(OUT/'synthetic_examples.csv')
summary=json.loads((OUT/'summary.json').read_text())
validation=json.loads((OUT/'validation.json').read_text())
cells=list(s.cell)
BLUE,ORANGE,INK,BG,GRID='#0072b2','#d55e00','#202733','#ffffff','#d8dde3'
plt.rcParams.update({'svg.fonttype':'none','font.family':'DejaVu Sans','font.size':11,
                     'axes.spines.top':False,'axes.spines.right':False,'axes.axisbelow':True,
                     'text.color':INK,'axes.labelcolor':INK,'xtick.color':INK,'ytick.color':INK})
stamp=datetime.now(timezone.utc).isoformat()
title='Battery response history through ARA'
source={'id':'history','label':'T475 — six-cell ARA response-history calculation',
        'path':'results/history_metrics.csv','url':'https://doi.org/10.35097/1969',
        'query':{'language':'python','engine':'Python / NumPy / pandas',
                 'description':'Confirmed T470-lineage historical path-minus-displacement applied to complete battery response waveforms; primary ascending development records only.',
                 'code':(ROOT/'analyze_history.py').read_text(encoding='utf-8'),
                 'tables_used':['selected_pulse_traces.csv','episode_metrics.csv','nominal_timing.json','history_metrics.csv','waveform_states.csv','cell_summary.csv','order_reference.csv'],
                 'filters':['P050_1, P050_2, P051_1, P051_2, P052_1, P052_2','Ascending / RT; nominal SOC 50%; inherited 24–26 C eligibility','61 points per 210-second response; no EIS, future function or other cell measurements'],
                 'metric_definitions':{'S':'Sum of consecutive waveform RMS distances, mV','D':'Waveform RMS distance from first observed response, mV','R_hist':'S minus D, mV; unsigned historical path excess'}}}
manifest={'version':1,'surface':'report','title':title,'description':'T475 · Confirmed ARA history cut · Six development cells',
          'generatedAt':stamp,'charts':[],'tables':[],'cards':[],'blocks':[],'sources':[source]}
snapshot={'version':1,'status':'ready','generatedAt':stamp,'datasets':{}}
notes=[]


def rows(df):
    return json.loads(df.to_json(orient='records'))


def md(key,body,source_backed=True):
    block={'id':key,'type':'markdown','body':body}
    if source_backed:block['sourceId']='history'
    manifest['blocks'].append(block)
    notes.append(body)


def table(key,label,df,cols):
    snapshot['datasets'][key]=rows(df)
    lines=['| '+' | '.join(l for f,l in cols)+' |','| '+' | '.join('---' for _ in cols)+' |']
    for _,r in df.iterrows():lines.append('| '+' | '.join(f'{r[f]:.4g}' if isinstance(r[f],(float,np.floating)) else str(r[f]) for f,l in cols)+' |')
    md(key,'### '+label+'\n\n'+'\n'.join(lines))


def axes_style(ax):
    ax.set_facecolor(BG)
    ax.grid(color=GRID,lw=.6,alpha=.7)
    ax.spines[['left','bottom']].set_color(GRID)
    ax.tick_params(colors=INK)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)


def arrow_path(ax,x,y,color=BLUE):
    ax.plot(x,y,'o-',color=color,lw=1.2,ms=3)
    for i in range(1,len(x)):
        ax.annotate('',xy=(x[i],y[i]),xytext=(x[i-1],y[i-1]),arrowprops={'arrowstyle':'->','color':color,'lw':.8})


def save_svg(fig,key,cell):
    buf=StringIO()
    if cell is None or cell==cells[0]:
        fig.savefig(FIG/f'{key}_qa.png',dpi=125,facecolor=BG)
    fig.savefig(buf,format='svg',metadata={'Date':None},facecolor=BG)
    plt.close(fig)
    svg=buf.getvalue();svg=svg[svg.index('<svg'):]
    svg=re.sub(r'width="[^"]+" height="[^"]+"','width="100%"',svg,count=1)
    stem=f'{key}_{cell or "cohort"}'
    (FIG/f'{stem}_light.svg').write_text(svg,encoding='utf-8')
    dark=svg
    for old,new in [(BG,'#171717'),(INK,'#e5e7eb'),(GRID,'#454545'),(BLUE,'#56b4e9'),(ORANGE,'#ff9b69')]:dark=dark.replace(old,new)
    (FIG/f'{stem}_dark.svg').write_text(dark,encoding='utf-8')
    # Theme-aware embedded SVG, preserving one vector per view and bounded payload.
    for old,var in [(BG,'--bg'),(INK,'--ink'),(GRID,'--grid'),(BLUE,'--blue'),(ORANGE,'--orange')]:svg=svg.replace(old,f'var({var})')
    return svg


def plot(key,cell=None):
    z=h[h.cell.eq(cell)].sort_values('check_index') if cell else h
    wv=waves[waves.cell.eq(cell)] if cell else waves
    if key=='waveforms':
        fig,axs=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
        n=len(z)
        chosen=[1,1+round((n-1)/3),1+round(2*(n-1)/3),n]
        for j,ix in enumerate(chosen):
            a=wv[wv.check_index.eq(ix)].sort_values('seq')
            kwargs={'color':[BLUE,BLUE,ORANGE,ORANGE][j],'linestyle':['-','--',':','-'][j],'lw':1.25,
                    'label':f'Check {ix} · day {a.day.iloc[0]:.0f}'}
            axs[0].plot(a.nominal_s,a.response_mV,**kwargs)
            early=a[a.nominal_s<=10]
            axs[1].plot(early.nominal_s,early.response_mV,marker='o',ms=3,**kwargs)
        for ax in axs:
            axes_style(ax);ax.axhline(0,color=INK,lw=.6);ax.set_ylabel('Voltage from own baseline (mV)')
        axs[0].set_xlabel('Nominal probe time (s)');axs[0].set_xlim(0,210)
        axs[0].set_ylim(waves.response_mV.min()*1.08,waves.response_mV.max()*1.08)
        axs[1].set_xscale('symlog',linthresh=.001)
        axs[1].set_xlim(0,10)
        axs[1].set_xticks([0,.001,.01,.1,1,10],['0','.001','.01','.1','1','10'])
        axs[1].set_xlabel('First pulse time (s; symlog scale)')
        axs[1].set_ylim(0,waves[waves.nominal_s<=10].response_mV.max()*1.08)
        axs[0].legend(fontsize=9,loc='lower right',frameon=False)
        axs[0].set_title('Complete response',loc='left');axs[1].set_title('Early response remains visible',loc='left')
    elif key=='increments':
        fig,ax=plt.subplots(figsize=(11,5.4),layout='constrained')
        matrix=wv.pivot(index='check_index',columns='seq',values='signed_response_step_mV').iloc[1:].to_numpy()
        t=wv[wv.check_index.eq(1)].sort_values('seq').nominal_s.to_numpy()
        edges=np.r_[t[0],(t[:-1]+t[1:])/2,t[-1]]
        lim=waves.signed_response_step_mV.abs().max()
        cmap=LinearSegmentedColormap.from_list('signed',[BLUE,'#ffffff',ORANGE])
        mesh=ax.pcolormesh(edges,np.arange(len(matrix)+1),matrix,cmap=cmap,vmin=-lim,vmax=lim,rasterized=True)
        ix=np.arange(len(matrix));stride=max(1,int(np.ceil(len(ix)/12)))
        ax.set_yticks(ix[::stride]+.5,[f'{j+1} → {j+2}' for j in ix[::stride]])
        ax.set_ylabel('Consecutive observed check-ups');ax.set_xlabel('Nominal time within probe (s)')
        ax.invert_yaxis();fig.colorbar(mesh,ax=ax,label='Signed change in response (mV)')
        ax.set_title('Rows are observations, not equally long time intervals',loc='left',fontsize=10)
    elif key=='path':
        fig,ax=plt.subplots(figsize=(11,4.7),layout='constrained');axes_style(ax)
        for field,label,c,style in [('primary_S_mV','Travelled route S',INK,'-'),('primary_D_mV','Direct displacement D',BLUE,'--'),('primary_R_mV','Historical excess S − D',ORANGE,':')]:
            ax.plot(z.day,z[field],marker='o',ms=3,color=c,ls=style,label=label)
        ax.set(xlabel='Days since first eligible primary check-up',ylabel='Waveform distance / path amount (mV)',xlim=(-8,610),ylim=(0,h.primary_S_mV.max()*1.08))
        ax.legend(loc='upper left',frameon=False,fontsize=10)
    elif key=='local':
        fig,axs=plt.subplots(2,1,figsize=(11,5.5),sharex=True,layout='constrained')
        for ax in axs:axes_style(ax)
        axs[0].plot(z.day,z.primary_local4_R_mV,'o-',color=ORANGE,ms=3)
        axs[0].set_ylabel('Four-state excess (mV)');axs[0].set_ylim(0,h.primary_local4_R_mV.max()*1.1)
        axs[0].set_title('Three observed transitions; first three states have no value',loc='left',fontsize=10)
        axs[1].vlines(z.day,z.gap_days*0,z.gap_days,color=BLUE,lw=1.4)
        axs[1].scatter(z.day,z.gap_days,color=BLUE,s=18)
        axs[1].set(xlabel='Days since first eligible primary check-up',ylabel='Gap since prior check (days)',xlim=(-8,610),ylim=(0,h.gap_days.max()*1.1))
    elif key=='order':
        fig,ax=plt.subplots(figsize=(11,4.5),layout='constrained');axes_style(ax)
        v=null[null.cell.eq(cell)].R_mV
        ax.hist(v,bins=np.linspace(0,null.R_mV.max()*1.02,45),color=BLUE,alpha=.5,edgecolor=INK,lw=.4)
        observed=s[s.cell.eq(cell)].primary_R_mV.iloc[0]
        ax.axvline(observed,color=ORANGE,lw=2,label=f'Observed: {observed:.2f} mV')
        ax.axvline(v.median(),color=INK,ls='--',lw=1,label=f'Reordered median: {v.median():.2f} mV')
        ax.set(xlabel='Historical excess under fixed-endpoint ordering (mV)',ylabel='Reference draws',xlim=(0,null.R_mV.max()*1.03))
        ax.legend(frameon=False,fontsize=10)
        ax.set_title('2,000 internal-state permutations; actual start and end held fixed',loc='left',fontsize=10)
    elif key=='sensitivity':
        fig,ax=plt.subplots(figsize=(11,4.6),layout='constrained');axes_style(ax)
        yy=np.arange(len(s))
        for off,name,label,col,marker in [(-.18,'primary','Time-weighted, centred',BLUE,'o'),(0,'equal_sample','Equal sample weights',ORANGE,'s'),(.18,'uncentred','Time-weighted, raw voltage',INK,'x')]:
            ax.scatter(100*s[f'{name}_R_fraction_S'],yy+off,color=col,marker=marker,s=42,label=label)
        ax.set_yticks(yy,cells);ax.invert_yaxis();ax.set_xlim(0,80)
        ax.set_xlabel('Excess as a share of sampled route length (%)')
        ax.legend(frameon=False,fontsize=9,loc='lower right')
    elif key=='context':
        fig,axs=plt.subplots(3,1,figsize=(11,6.7),sharex=True,layout='constrained')
        settings=[('input_step_RMS_A',1000,'Input change RMS (mA)',BLUE),('baseline_change_mV',1,'Baseline change (mV)',ORANGE),('temperature_change_C',1,'Temperature change (°C)',INK)]
        for ax,(field,scale,label,col) in zip(axs,settings):
            axes_style(ax);ax.plot(z.day,z[field]*scale,'o-',ms=3,color=col);ax.axhline(0,color=GRID,lw=1)
            ax.set_ylabel(label)
            low,high=(h[field]*scale).min(),(h[field]*scale).max();pad=max((high-low)*.12,.001)
            ax.set_ylim(min(0,low)-pad,high+pad)
        axs[-1].set(xlabel='Days since first eligible primary check-up',xlim=(-8,610))
    elif key=='counts':
        fig,axs=plt.subplots(2,3,figsize=(12,6.2),sharex=True,sharey=True,layout='constrained')
        for ax,cl in zip(axs.flat,cells):
            a=h[h.cell.eq(cl)];axes_style(ax)
            ax.plot(a.observed_steps,a.primary_S_mV,'o-',ms=2.5,color=BLUE,label='S')
            ax.plot(a.observed_steps,a.primary_R_mV,'s:',ms=2.5,color=ORANGE,label='S − D')
            ax.set_title(f'{cl} · {len(a)} states',loc='left',fontsize=10)
            ax.set(xlim=(0,28),ylim=(0,h.primary_S_mV.max()*1.08))
        axs[0,0].legend(frameon=False,ncol=2,fontsize=9)
        fig.supxlabel('Number of observed transitions');fig.supylabel('Path amount (mV)')
    elif key=='portrait':
        fig,ax=plt.subplots(figsize=(10,5),layout='constrained');axes_style(ax)
        arrow_path(ax,z.response_1s_mV.to_numpy(),z.response_10s_mV.to_numpy())
        for j in [0,len(z)-1]:
            r=z.iloc[j];ax.annotate('Start' if j==0 else 'Latest',(r.response_1s_mV,r.response_10s_mV),xytext=(6,7),textcoords='offset points',fontsize=10)
        ax.set(xlabel='First-pulse 1 s response (mV)',ylabel='First-pulse 10 s response (mV)',
               xlim=(h.response_1s_mV.min()-2,h.response_1s_mV.max()+3),ylim=(h.response_10s_mV.min()-3,h.response_10s_mV.max()+4))
        ax.set_title('Two-coordinate illustration; the metric uses the complete waveform',loc='left',fontsize=10)
    elif key=='synthetic':
        fig,axs=plt.subplots(1,3,figsize=(12,4.3),layout='constrained')
        for ax,(name,a) in zip(axs,synthetic.groupby('example',sort=False)):
            axes_style(ax);arrow_path(ax,a.x.to_numpy(),a.y.to_numpy());last=a.iloc[-1]
            ax.set_title(name.replace(' + ','\n+ '),loc='left',fontsize=10)
            ax.set_xlabel('Illustrative coordinate 1');ax.set_ylabel('Illustrative coordinate 2')
            ax.text(.02,.98,f'S={last.S:.2f}  D={last.D:.2f}\nExcess={last.excess:.2f}',transform=ax.transAxes,va='top',fontsize=9,bbox={'facecolor':BG,'edgecolor':'none','alpha':.85})
    else:raise ValueError(key)
    for ax in fig.axes:
        for text in list(ax.texts)+[ax.title]:text.set_color(INK)
    return save_svg(fig,key,cell)


def figure(key,label,caption,select=True):
    cl=cells if select else [None]
    styles='''<style>:root{color-scheme:light dark;--bg:#ffffff;--ink:#202733;--grid:#d8dde3;--blue:#0072b2;--orange:#d55e00}body{font:14px/1.5 system-ui,sans-serif;color:var(--ink);overflow-x:hidden}h3{font-size:18px;margin:0 0 7px}.caption{font-size:13px;margin:6px 0 12px}.panel{display:none}svg{display:block;width:100%;height:auto}svg text{font-family:system-ui,sans-serif!important}.choice{display:inline-block;padding:4px 7px;margin:0 8px 8px 0;border:1px solid var(--grid);border-radius:4px;cursor:pointer}input{accent-color:var(--blue)}input:focus-visible+label{outline:2px solid var(--blue)}@media(prefers-color-scheme:dark){:root{--bg:#171717;--ink:#e5e7eb;--grid:#454545;--blue:#56b4e9;--orange:#ff9b69}}@media print{.choice,input{display:none}.panel{display:block!important}}</style>'''
    parts=[styles,f'<h3>{escape(label)}</h3>',f'<p class="caption">{escape(caption)}</p>']
    if select:
        for i,cell in enumerate(cl):parts.append(f'<input type="radio" name="cell" id="cell{i}" {"checked" if i==0 else ""}><label class="choice" for="cell{i}">{cell}</label>')
        parts.append('<style>'+''.join(f'#cell{i}:checked~.panels>.p{i}{{display:block}}' for i in range(len(cl)))+'</style>')
    else:parts.append('<style>.panel{display:block}</style>')
    parts.append('<div class="panels">')
    for i,cell in enumerate(cl):parts.append(f'<div class="panel p{i}">'+plot(key,cell)+'</div>')
    parts.append('</div><p class="caption">'+('Cell buttons apply only to this figure. Same axes across cell views. ' if select else '')+'Source: '+('illustrative synthetic instrument checks; arbitrary units.' if key=='synthetic' else 'Luh–Blank v2, six development cells, primary ascending probes.')+'</p>')
    block={'id':key+'_figure','type':'html','body':''.join(parts),'layout':'full'}
    if key!='synthetic':block['sourceId']='history'
    manifest['blocks'].append(block)
    notes.append(f'[{label} — interactive figure](report.html)\n\n{caption}')


md('title','# '+title+'\n\n9 September 2026 · T475 · Confirmed response-history cut · Descriptive development analysis',False)
lo,hi=100*s.primary_R_fraction_S.min(),100*s.primary_R_fraction_S.max()
md('summary',f'## The endpoint leaves out part of the measured route\n\nThe existing ARA historical relation instrument has now been applied to **120 complete response waveforms from six continuing cells**, giving **114 observed transitions**. Each waveform is a smaller diagnostic view; the battery and its later energy-delivery ability remain the larger identity and functional question.\n\nEvery cell has positive historical path excess: the measured route is longer than the direct distance from its first response to its latest one. Excess accounts for **{lo:.1f}–{hi:.1f}% of sampled route length** under the declared metric. This percentage is geometric route length, not a fraction of energy, damage or information content.\n\nIn all six cells, chronological ordering gives a shorter route than every one of its 2,000 fixed-endpoint reorderings. The record is temporally organised, but gradual drift and noise also produce this result. **The cells with the largest endpoint changes do not have the largest excess:** it is not a monotone health or Time score.\n\nThis run establishes an implemented ARA history reading at the confirmed cut. It does not identify the complete Connection/Time phases or test future energy prediction.')
md('definition','## One response shape is one measured state\n\nAt each primary check-up, keep all 61 voltage samples from the 210 s programmed probe and subtract that probe’s starting voltage. A fixed time-weighted RMS metric compares complete curves in millivolts. Dense millisecond samples are not given extra weight just because they are numerous. The early responses and baseline are still shown separately.\n\n**S** adds the distances between successive response shapes. **D** measures the direct distance from the first shape to the present shape. Historical **R_AB = S − D** records the extra route that an endpoint view leaves out. The signed shape changes and their dates are retained because this scalar alone cannot give direction.\n\nThe source sequence is +I for 10 s, −I for 10 s, rest for 10 s, then +I for 60 s, −I for 60 s and rest for 60 s. It is a controlled probe, not evidence that the cell naturally oscillates at those periods. Up means continuing-cell history; down means the smaller response view. No numerical octave or 0/2 pole assignment is imposed.')
figure('waveforms','Complete response shapes at four chronological points','First, one-third, two-thirds and latest observed check-ups. Full probe on the left; early pulse detail on the right. Lines connect actual samples without smoothing.')
md('wave_reading','The imposed schedule supplies the repeated comparison. Voltage response is free to change in amplitude, shape and relaxation. Two snapshots can look similar while their intervening shapes differ; conversely, a substantial final change can follow a relatively direct route. Neither branch is automatically repair, damage, Connection or Time.')
figure('increments','Signed changes between consecutive response shapes','Orange means the later response is higher at that probe time; blue means lower. These are signed measured changes, not phase names. Rows are successive observed intervals and can span different numbers of days.')
md('path_reading','## Excess and endpoint displacement describe different features\n\nThe route and endpoint should be read together. P050_1 has a final direct displacement of **6.08 mV** and excess of **11.32 mV**; P052_2 has a much larger displacement of **20.22 mV** but excess of **3.38 mV**. These cells cover different durations, numbers of check-ups and aging conditions. The comparison demonstrates why raw excess cannot rank battery health.\n\nPositive excess can arise from turns, reversals, changes in the relative parts of the waveform, or measurement/context variation. It is not automatically an internal memory mechanism. The plotted route samples check-ups; changes between them are unobserved.')
figure('path','Travelled route, direct displacement and historical excess','All quantities use the same complete-waveform metric in mV. Calendar gaps are drawn at their real spacing; connecting lines do not reconstruct unobserved evolution.')
table('cell_table','Exact per-cell history summary',s,[('cell','Cell'),('episodes','Observed states'),('span_days','Covered days'),('primary_S_mV','S (mV)'),('primary_D_mV','D (mV)'),('primary_R_mV','Excess (mV)')])
md('sampling','## The observation window is part of the reading\n\nCumulative path amount grows as more transitions are observed. A four-state local reading holds the number of transitions at three, but those windows still span unequal time. Most check-up gaps are about 21 days; the largest is about 62.6 days. A sparse record can miss detours and returns.\n\nThe first three states have no four-state value. These missing entries remain undefined rather than being replaced by zero. All six cells remain development material; 120 repeated observations are not 120 independent cells.')
figure('local','Local four-state excess and observation gaps','Top: the latest four observed states. Bottom: actual gap since the previous eligible primary check-up. The two panels share their calendar axis.')
figure('counts','Path amount against number of observations','Each panel retains one cell. This view changes the horizontal axis from days to observed transitions; it does not convert the measurement into a physical clock.',False)
md('ordering','## Chronological routes are shorter than reordered routes\n\nFor every cell, all 2,000 reorderings of the internal states have more excess than the chronological record. The first and last states remain fixed, so this comparison changes route order while leaving direct displacement unchanged.\n\nThis shows that nearby-in-time observations tend to form a more economical route through measured response space. Smooth degradation, stable operating progression and correlated measurement variation can also do this. The comparison does not isolate causal carryover or prove that the battery stores this geometrical path. Reversal preserves final S, D and excess, so the scalar cannot distinguish forward from backward chronology.')
figure('order','Fixed-endpoint order reference','Histogram: 2,000 reordered paths for the selected cell. Orange line: chronological result. This is a descriptive reference distribution, not a success gate or universal p-value.')
md('sensitivity','## Changing the metric changes the amount\n\nPositive excess remains in all cells under both planned alternatives: equal weight per recorded sample and time-weighted uncentred voltage. The exact fractions change, sometimes appreciably. The early sampling pattern and the retained voltage baseline therefore matter to the numerical result.\n\nAll readings are retained; none was selected afterward for a stronger effect. The primary metric weights the response by nominal elapsed time. Equal-sample weighting gives greater influence to the densely sampled pulse transitions. Uncentred voltage includes the changing pre-probe state as well as the response.')
figure('sensitivity','Metric sensitivity by cell','Dots show excess divided by the total sampled route under each declared metric. This is a route fraction, not an ARA phase allocation or a battery efficiency.',False)
md('context','## The input and baseline are close, but not identical\n\nThe largest successive current-waveform difference is **7.47 mA RMS**, compared with programmed pulses near 1 A. The pre-probe voltage range across a cell’s recorded history is **1.9–18.5 mV**, and the within-cell temperature ranges are **0.41–1.12 °C**. All records pass the inherited 24–26 °C criterion, but they are not identical internal states.\n\nThese measurements remain possible contributors to the response route. Current, voltage baseline and temperature are shown in their own units. They are not added to the response vector as interchangeable shares, and this run does not claim to have removed their effects.')
figure('context','Observed input and context changes','Successive changes in imposed current waveform, pre-probe voltage and mean temperature. First-state changes are undefined. The plots expose context variation without interpreting it as a causal explanation.')
md('orientation','## Direction needs the path, not only its length\n\nThe signed transition heatmap retains how each part of the response changed. This companion two-coordinate view makes chronological direction easier to see using the first positive pulse’s 1 s and 10 s voltage responses. It is a projection; it omits the rest of the waveform and does not supply an independent A/B pair or Di-ARA.')
figure('portrait','A two-coordinate view of response history','Arrows follow check-up order. Both coordinates come from the same measured voltage wave. Neither is a complete independent ARA phase.')
md('toy','## Why positive excess alone is insufficient\n\nAn exactly straight monotone path has zero excess. An out-and-back path has positive excess even when its endpoint returns to its start. Independent measurement noise around an unchanged latent state can also produce substantial excess. These synthetic examples test the instrument’s meaning; their scale is arbitrary and is not a battery noise estimate.',False)
figure('synthetic','Synthetic instrument checks','Illustrative two-dimensional states only. The noisy example has a fixed latent state and independent simulated measurement error; its travelled path is nevertheless nonzero.',False)
md('method','## The bridge from the cell to this ARA reading\n\n**Physical identity:** a continuing Li-ion cell coupled to the circuit/controller and thermal environment. **Raw measurement:** its complete terminal voltage response and imposed current under the source protocol. **Transformation:** voltage relative to the observed start, followed by a fixed trapezoidal time-weighted waveform distance. **ARA instrument:** the T470/T463/T464 lineage’s historical path-minus-displacement, plus retained direction and a local four-state view. **Bounded result:** the endpoint omits measurable sampled route geometry.\n\nThe weights are w₀=(t₁−t₀)/2, wᵢ=(tᵢ₊₁−tᵢ₋₁)/2 for interior points and w₆₀=(t₆₀−t₅₉)/2. They sum to 210 s. Each coordinate is Xₙ,ᵢ=√(wᵢ/210 s) × 1000[Vₙ(tᵢ)−Vₙ(0)]. Distances and accumulated amounts are in mV.\n\nThis is an operational state metric; it is not a literal spatial distance inside the battery. The full waveforms, weights, signed increments and native context are saved. The baseline is retained outside the centred metric. No fitted endpoint, lifespan or future function determines the coordinates.\n\nThe current records were already viewed in the broad calibration. The new operator and sensitivities were recorded before this calculation, but this is development work, not a blind discovery or transfer test.')
md('monotonicity','### The accumulated trace has a built-in direction of growth\n\nAppending a state adds a step of length l, while direct displacement can increase by at most l. Therefore the change in excess is l − change in D ≥ 0: cumulative historical excess cannot decrease. This follows from the triangle inequality, even for noise-only observations. Its upward trend is not independent evidence for irreversible physical change or an arrow of Time. The local four-state trace can rise or fall as its observation window moves; signed waveform increments retain additional direction.',False)
md('validation',f'## Separate verdicts\n\n**Translation:** Dylan confirmed the new cut with “Yes — that is the intended cut.” The continuing cell, smaller response view and larger energy-delivery function were preserved.\n\n**Implementation:** {validation["count"]} arithmetic, scope and source-preservation checks pass. A separate direct weighted-sum calculation reproduces the full path and local windows; the maximum full-path discrepancy is about 2.1×10⁻¹⁴ mV. Exact reversal and synthetic straight/return checks pass. These checks validate calculation, not physical theory.\n\n**Geometry:** the historical response route contains excess beyond endpoint displacement, has structured chronological ordering, and depends on the declared metric and observation window.\n\n**Physical interpretation:** complete Connection/Time phases, causal memory, repair/damage and fractal scale transfer remain unresolved. Input/context changes and measurement noise have not been independently removed.\n\n**Prediction:** not tested. No untouched-cell, EIS, capacity or future delivered-energy outcome was opened.\n\n**Pivot log:** no change of confirmed identity, primary stage, cohort, waveform metric, window or interpretation after approval. Fixed weighting and raw/centred alternatives were declared before the run. All exclusions are inherited from the prior calibration; two primary episodes were excluded there for temperature.')
md('next','## The next bridge is independent function\n\nThis ARA layer gives us a concrete history object to carry forward: the current full response, its signed route and its sampled historical excess. The next question is whether that history helps explain or predict the battery’s ability to perform another standardized energy-delivery function.\n\nBefore opening new function outcomes, freeze a comparison using the same permitted inputs and history for ARA and conventional models, plus simple current-state and persistence references. A positive result must survive untouched cells; a negative result would constrain this particular history representation.\n\nThe remaining geometric question is how the diagnostic relates to retained Connection and its counterpart. We have not answered that by defining the other phase as a remainder. The main empirical questions are which parts of the route reflect changed input/context, which persist in independently measured function, and whether the representation transfers across cells and measurement schedules.')
md('sources','## Sources and reproducibility\n\nData: Matthias Luh and Thomas Blank, *Comprehensive battery aging dataset*, version 2, [DOI 10.35097/1969](https://doi.org/10.35097/1969); source methods in [Scientific Data (2024)](https://www.nature.com/articles/s41597-024-03831-x). This run reads only the prior six-cell calibration’s saved primary pulse records. Archive/member hashes remain in that calibration’s manifest; this run records checksums of its immediate inputs, approved execution specification and analysis script.\n\nThe local companion files are `EXECUTION_SPEC_2026-09-09.md`, `analyze_history.py`, `validate_history.py`, `results/source_manifest.json`, `results/history_metrics.csv`, `results/waveform_states.csv`, `results/order_reference.csv`, `results/cell_summary.csv`, `results/validation.json` and the light/dark SVG exports in `figures/`. The Markdown companion preserves the narrative and exact table. The portable report is a local snapshot, with no live external connection.',False)

snapshot['datasets']['history']=rows(h)
snapshot['datasets']['summary']=rows(s)
quality=pd.read_csv(OUT/'primary_quality_ledger.csv')
coverage_sql='''SELECT cell,
 SUM(CASE WHEN eligible = 1 THEN 1 ELSE 0 END) AS Eligible,
 SUM(CASE WHEN eligible = 0 THEN 1 ELSE 0 END) AS "Temperature excluded"
FROM primary_quality_ledger GROUP BY cell ORDER BY cell'''
with sqlite3.connect(':memory:') as connection:
    quality.to_sql('primary_quality_ledger',connection,index=False)
    coverage=pd.read_sql_query(coverage_sql,connection)
snapshot['datasets']['coverage']=rows(coverage)
manifest['sources'].append({'id':'coverage_source','label':'Primary eligibility counts from the unchanged quality ledger',
    'path':'results/primary_quality_ledger.csv','url':'https://doi.org/10.35097/1969',
    'query':{'language':'sql','engine':'SQLite','sql':coverage_sql,
             'description':'Actual count query executed over the primary quality CSV loaded into an in-memory SQLite table. Eligibility was fixed in the preceding terminal calibration; no response-based filter is added.',
             'tables_used':['primary_quality_ledger'],'filters':['Primary Ascending / RT stage only; six preselected cells'],
             'upstream':'The original eligibility calculation and source files are documented by the prior calibration; this query only counts those retained flags.'}})
manifest['charts'].append({'id':'coverage','title':'Primary probe coverage','type':'bar','dataset':'coverage',
    'sourceId':'coverage_source','layout':'full','xAxisTitle':'Physical cell','yAxisTitle':'Primary probe episodes',
    'encodings':{'x':{'field':'cell','type':'nominal'},'y':{'fields':['Eligible','Temperature excluded'],'type':'quantitative'}},
    'settings':{'groupMode':'stacked','sort':'none'},'palette':{'kind':'categorical'},'maxRows':12})
at=next(i for i,b in enumerate(manifest['blocks']) if b['id']=='validation')
manifest['blocks'].insert(at,{'id':'coverage_note','type':'markdown','sourceId':'history',
    'body':'## Primary coverage remains fixed\n\nThe selected primary stage contains 122 probes: 120 eligible and two excluded by the earlier temperature rule. This ARA run applies no new response-based exclusions. The secondary descending stage is not mixed into this cut.'})
manifest['blocks'].insert(at+1,{'id':'coverage_block','type':'chart','chartId':'coverage','layout':'full'})
artifact={'surface':'report','manifest':manifest,'snapshot':snapshot,'sources':manifest['sources'],
          'package_info':{'root':'.','manifestPath':'results/artifact.json','snapshotPath':'results/artifact.json'}}
(OUT/'artifact.json').write_text(json.dumps(artifact,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
(ROOT/'BATTERY_ARA_HISTORY_REPORT.md').write_text('\n\n'.join(notes),encoding='utf-8')
plan={'audience':'technical','delivery':'portable local HTML','figure_groups':11,
      'chart_families':['waveform overlays','signed heatmap','history lines','gap stems','permutation histogram','sensitivity dot comparison','directed projection','synthetic paths'],
      'static_renderer':'Matplotlib SVG in canonical HTML blocks; inherited native numeric-axis failure from first battery report',
      'required_structure':'title; summary; defined cut and metric; visual evidence; method; sensitivities and limitations; separate verdicts; next step and open questions',
      'source_datasets':'full scientific rows saved in CSV; bounded history and summary rows in canonical snapshot',
      'svg_files':len(list(FIG.glob('*.svg'))),'artifact_bytes':(OUT/'artifact.json').stat().st_size}
(OUT/'report_plan.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
print(json.dumps(plan,indent=2))
