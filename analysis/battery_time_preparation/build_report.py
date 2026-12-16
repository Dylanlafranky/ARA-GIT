"""Build canonical report artifact and an auditable Markdown companion from reviewed calibration outputs."""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parent; OUT=ROOT/'results'
data=json.loads((OUT/'report_datasets.json').read_text(encoding='utf-8'))
summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
m=pd.DataFrame(data['metrics']); tr=pd.DataFrame(data['traces']); au=pd.DataFrame(data['quality']); pairs=pd.DataFrame(data['pairs'])
primary=m[m.stage=='Ascending / RT'].copy()
stamp='2026-09-06T00:00:00+10:00'
title='Battery pulse geometry across a continuing cell’s history'
manifest={'version':1,'surface':'report','title':title,'description':'Approved measurement calibration — six development cells; phase roles remain unresolved.','generatedAt':stamp,'charts':[],'tables':[],'cards':[],'blocks':[],'sources':[{'id':'calibration','label':'Luh–Blank pulse calibration; six selected cells','path':str(OUT/'episode_metrics.csv'),'url':'https://doi.org/10.35097/1969','query':{'language':'python','description':'Native pulse metrics calculated by analyze_calibration.py under the recorded execution specification.','tables_used':['cell_plsv2.zip — P050_1, P050_2, P051_1, P051_2, P052_1, P052_2'],'filters':['soc_nom=50; source-stage-specific comparisons','complete 61-point sequence; finite signals; mean temperature 24–26 C','no EOC, capacity, EIS or other cell records opened']}}]}
snapshot={'version':1,'status':'ready','generatedAt':stamp,'datasets':{}}
manifest['sources'][0]['query']['sql']=(ROOT/'analyze_calibration.py').read_text(encoding='utf-8')
manifest['sources'][0]['query']['engine']='python'
manifest['sources'][0]['path']='results/episode_metrics.csv'
manifest['sources'][0]['query']['tables_used']=[v['name'] for v in json.loads((OUT/'source_manifest.json').read_text())['members'].values()]
notes=[]

def rows(df): return json.loads(df.to_json(orient='records'))
def md(key,body,source=True):
    b={'id':key,'type':'markdown','body':body}
    if source: b['sourceId']='calibration'
    manifest['blocks'].append(b);notes.append(body)
def chart(key,title,df,x,y,xlabel,ylabel,color=None,kind='line',extra=None):
    snapshot['datasets'][key]=rows(df)
    enc={'x':{'field':x,'type':'quantitative' if pd.api.types.is_numeric_dtype(df[x]) else 'nominal','label':xlabel},'y':{'field':y,'type':'quantitative','label':ylabel}}
    if color: enc['color']={'field':color,'type':'nominal','label':color.replace('_',' ')}
    c={'id':key,'title':title,'type':kind,'dataset':key,'sourceId':'calibration','encodings':enc,'layout':'full','xAxisTitle':xlabel,'yAxisTitle':ylabel,'palette':{'kind':'categorical'},'settings':{'showPoints':'always','sort':'none'},'maxRows':5000}
    if extra: c.update(extra)
    manifest['charts'].append(c);manifest['blocks'].append({'id':key+'_block','type':'chart','chartId':key,'layout':'full'})
    notes.append(f'[Interactive figure: {title}](report.html)')
def table(key,title,df,cols):
    snapshot['datasets'][key]=rows(df)
    manifest['tables'].append({'id':key,'title':title,'dataset':key,'sourceId':'calibration','defaultSort':{'field':cols[0][0],'direction':'asc'},'columns':[{'field':f,'label':l,'type':'number' if pd.api.types.is_numeric_dtype(df[f]) else 'text'} for f,l in cols],'layout':'full'})
    manifest['blocks'].append({'id':key+'_block','type':'table','tableId':key,'layout':'full'})
    lines=['| '+' | '.join(l for f,l in cols)+' |','| '+' | '.join('---' for _ in cols)+' |']
    for _,r in df.iterrows():
        lines.append('| '+' | '.join(f'{r[f]:.4g}' if isinstance(r[f],(float,np.floating)) else str(r[f]) for f,l in cols)+' |')
    notes.append('\n'.join(lines))

md('title','# '+title+'\n\n6 September 2026 · Measurement calibration · Luh–Blank version 2',False)
md('summary','## The same imposed sequence reveals a changing receiver response\n\nSix cells show a time-dependent voltage response, relaxation after reversal, and changing effective pulse resistance across repeated check-ups. Their gross incoming and outgoing charge nearly cancel, while the voltage trajectory and finite-rest residual remain structured. These are useful measured cuts for the proposed ARA investigation; **the Connection/Time phase assignment and predictive rule are still open**.\n\nThe main calibration contains **180 complete eligible episodes and 10,980 samples**. It also exposes two practical limits: a misleading source resistance label and a temperature imbalance between diagnostic stages. No future delivered-energy outcomes were opened, and no forecasting result is claimed. This report completes the approved first measurement stage.')
overview=pd.DataFrame([{'cells':6,'eligible':180,'excluded':67,'primary':120}]);snapshot['datasets']['overview']=rows(overview)
for field,label in [('cells','Physical cells'),('eligible','Eligible episodes'),('excluded','Temperature exclusions')]:
    manifest['cards'].append({'id':field,'dataset':'overview','sourceId':'calibration','metrics':[{'label':label,'field':field,'format':'number'}]})
manifest['blocks'].append({'id':'overview_strip','type':'metric-strip','cardIds':['cells','eligible','excluded']})

md('scope','## The measurement starts at the cell boundary\n\nThe containing identity is one continuing Li-ion cell. The current source, controller and thermal bath remain explicit external relationships. A **210 s diagnostic sequence** is a candidate child boundary, not an established ARA identity. Recorded “charging” and “discharging” name current directions at the terminals; neither determines a Connection/Time pole.\n\nAll six development cells age at 25 °C, in a 10–90% nominal charge-state window, with 1 C discharge. P050, P051 and P052 use 0.33, 1 and 1.67 C charging, respectively; replicas 1 and 2 are opened. Replica 3 and the other conditions remain sealed. There are only two cells per charging condition, so rate comparisons are descriptive.\n\nThe primary probe is at nominal 50% charge state, approached from below during the room-temperature check. The secondary probe reaches nominal 50% from above later in the same check-up. **Nominal charge state is not an independently verified identical internal state.**')
cohort=pd.DataFrame(data['cell_summary']);pc=cohort[cohort.stage=='Ascending / RT'].copy()
table('cohort','Primary cohort and observed coverage',pc,[('cell','Cell'),('charge_rate','Aging charge rate'),('episodes','Episodes'),('span_days','Covered days'),('first_r1s_mOhm','First 1 s response (mΩ)'),('last_r1s_mOhm','Latest 1 s response (mΩ)')])

# Fixed chronological examples, not selected by shape.
example=[];quartiles=[]
for cell,g in primary.groupby('cell'):
    g=g.sort_values('timestamp')
    for label,i in [('First',0),('Latest',len(g)-1)]:
        e=g.iloc[i]; z=tr[(tr.cell==cell)&(tr.stage==e.stage)&(tr.block==e.block)].copy();z['history']=label;example.append(z)
    for label,pct in [('First',0),('One third',1/3),('Two thirds',2/3),('Latest',1)]:
        e=g.iloc[round(pct*(len(g)-1))];z=tr[(tr.cell==cell)&(tr.stage==e.stage)&(tr.block==e.block)].copy();z['history']=label;quartiles.append(z)
ex=pd.concat(example,ignore_index=True);qt=pd.concat(quartiles,ignore_index=True)

md('sequence','## Reversal happens before the rest interval\n\nThe complete sequence is +current for 10 s, −current for 10 s, rest for 10 s, then +current for 60 s, −current for 60 s and rest for 60 s. A transition sample belongs to the preceding segment. This ordering matters: the negative pulse begins in the state left by the positive pulse.\n\nUse the cell selector for the next five figures. The first and latest **eligible** primary episodes are chosen chronologically. Time runs left to right; voltage and current are measured, while the intrasequence time axis is the source’s nominal sequence lookup. Individual panels may rescale vertically when changing cells; compare native values and the cohort figures, not panel height.')
chart('input','Full recorded current sequence',ex,'nominal_s','current_A','Nominal probe time (s)','Terminal current (A)','history')
chart('voltage','Full terminal voltage response',ex,'nominal_s','voltage_V','Nominal probe time (s)','Terminal voltage (V)','history')
md('centered_reading','Centering each trace on its own pre-probe voltage reveals the shape of the response without claiming that its baseline is the same internal state. The imposed waveform is similar across these examples; the response amplitude and trajectory change. This is an input–response observation, not discovery of an autonomous waveform.')
chart('centered','Voltage relative to each pre-probe state',ex,'nominal_s','delta_voltage_mV','Nominal probe time (s)','V − pre-probe V (mV)','history')
md('short_reading','The short sequence preserves both current directions and the following rest. Its 30 s endpoint is compared with its own 0 s starting voltage. The resulting finite residual depends on preceding transfer and incomplete equilibration; it is not a direct amount of retained Connection.')
chart('short','Short sequence and first rest',ex[ex.nominal_s<=30],'nominal_s','delta_voltage_mV','Nominal probe time (s)','V − pre-probe V (mV)','history')
rel=ex[ex.nominal_s>=150].copy();rel['rest_s']=rel.nominal_s-150
md('rest_reading','The long rest begins at 150 s after both signs of the long pulse. This zoom shows the remaining voltage response over the following 60 s. Its reference is the voltage at 30 s, before that subloop. The first point is still the pre-switch reading, so the immediate jump belongs to the removal of the applied current.')
chart('relax','Long-rest trajectory',rel,'rest_s','long_relax_mV','Nominal time since long rest starts (s)','V − start of long subloop (mV)','history')

md('portrait_reading','## The path contains more than a charge/discharge label\n\nThis phase portrait plots measured current against centered voltage for the same selected cell’s latest primary episode. Colour indicates the commanded segment type. Hover for nominal time and sequence index, and use the time plots above to follow the order: positive → negative → rest, then repeat at the longer duration. Multiple points at similar current have different voltages; the controller label alone does not specify the response state. A loop-like portrait is compatible with ordinary battery dynamics and does not establish ARA poles.')
iv=ex[ex.history=='Latest'].copy();iv['segment']=np.where(iv.seq.between(1,9)|iv.seq.between(28,38),'Positive',np.where(iv.seq.between(10,18)|iv.seq.between(39,49),'Negative','Rest / boundary'))
chart('portrait','Current–voltage phase portrait',iv,'current_A','delta_voltage_mV','Measured current (A)','Centered voltage (mV)','segment','scatter')
manifest['charts'][-1]['encodings']['tooltip']=[{'field':'nominal_s','label':'Nominal time (s)'},{'field':'seq','label':'Sequence point'}]

md('resistance_story','## Pulse resistance increases across the observed history\n\nThe next three figures retain individual cells and native milliohms. Effective 1 s pulse resistance is ΔV/ΔI from the pre-pulse state to the 1 s sample. It increases from first to latest eligible primary episode in all six cells, by **27.7% to 93.6%**. These endpoints cover different durations and are not a controlled comparison of aging rates. Within a cell, the same test is reading a changing electrical response.\n\nAll plots below run forward in days since that cell’s first eligible diagnostic. Each line is one physical cell; repeated episodes are not independent replications. All are descriptive development data.')
for param,rate in [('P050','0.33 C'),('P051','1 C'),('P052','1.67 C')]:
    chart('history_'+param,f'Native 1 s response — {rate} charging cohort',primary[primary.cell.str.startswith(param)],'day','r1s_mOhm','Days since first eligible diagnostic','Effective pulse resistance (mΩ)','cell')
    md('explain_'+param,f'The two traces above are {param}_1 and {param}_2. Their point spacing shows the actual available diagnostic cadence, and their endpoints show the observation boundary. Different final dates and cell-specific variation prevent treating the endpoint change as a universal trajectory or lifespan fraction.')

md('response_times','The early and sustained responses differ even within one imposed positive pulse. Comparing 10 ms, 1 s and 10 s effective response at the same check-up retains that time dependence without assigning each value a separate mechanism or adding them into a Te-ARA total.')
rr=primary.melt(id_vars=['cell','day'],value_vars=['r10ms_mOhm','r1s_mOhm','r10s_mOhm'],var_name='response_time',value_name='resistance_mOhm')
rr['response_time']=rr.response_time.map({'r10ms_mOhm':'10 ms','r1s_mOhm':'1 s','r10s_mOhm':'10 s'})
chart('response_times','Three response times through the cell history',rr,'day','resistance_mOhm','Days since first eligible diagnostic','Effective pulse resistance (mΩ)','response_time')

md('normalized_reading','## A 0–2 display preserves a ratio, not a physical phase assignment\n\nFor this display only, s is the positive 1 s resistance divided by its first eligible value, and x = 2s/(1+s). Thus x=1 is the initial reference **by construction**. The native resistance above remains the measured quantity behind the chart. This is an exact reciprocal-ratio display; its endpoints are not measured battery singularities and it is not a Time estimator.')
chart('normalized','Reciprocal display of the same 1 s response',primary,'day','display_x','Days since first eligible diagnostic','Display x = 2s/(1+s)','cell')
manifest['charts'][-1]['referenceLines']=[{'axis':'y','value':1,'label':'Initial reference (defined)'}]

md('residual_story','## Near-balanced charge transfer leaves a finite response\n\nAcross the 180 eligible episodes, median incoming charge is **70.106 C**, median absolute net charge is **0.140 C**, and median absolute voltage residual after the long rest is **1.25 mV**. Electrical energy input minus output has median **4.50 J**. The differences are measured/calculated boundary accounts, not a decomposition into heat, stored chemistry or damage.\n\nThe two charts below separate signed net charge from the long-rest residual for the selected cell. A small net transfer does not erase the ordered path, but neither proves that its residue is the missing Time-facing quantity.')
chart('netcharge','Signed net charge through the complete probe',primary,'day','q_net_C','Days since first eligible diagnostic','Incoming − outgoing charge (C)')
chart('residual','Long-rest residual across check-ups',primary,'day','long_residual_mV','Days since first eligible diagnostic','V(210 s) − V(30 s) (mV)')
md('residual_spread','The distributions show the full within-cell spread of the long-rest residual in the primary diagnostic stage. A median alone would hide episodic changes and outliers. All values remain tied to six development cells; this is not a population estimate.')
chart('residual_distribution','Long-rest residual by cell',primary,'cell','long_residual_mV','Physical cell','Long-rest residual (mV)',None,'boxPlot')

md('stage_story','## Diagnostic approach remains a possible confound\n\nThere are **56 one-to-one pairs** of ascending and later descending nominal-50% episodes within 48 hours. Their median separation is **17.82 hours**; the descending minus ascending 1 s response has median **−0.428 mΩ**. This difference cannot isolate a history mechanism: the stages have fixed order, approximate charge-state matching, intervening diagnostics and residual temperature differences.\n\nThe figure shows every eligible pair for the selected cell. Pairing is chronological and frozen at 48 hours, not chosen from whichever response agrees.')
chart('paired','Within-check-up stage difference',pairs,'day','difference_r1s_mOhm','Days since first eligible diagnostic','Descending − ascending 1 s response (mΩ)')
manifest['charts'][-1]['referenceLines']=[{'axis':'y','value':0,'label':'Equal response'}]
md('stage_control','The same paired episodes also differ in starting voltage. This is an ordinary alternative explanation to retain when considering a geometric history effect; nominal 50% does not guarantee identical electrochemical state.')
chart('pair_voltage','Starting-voltage difference for the paired stages',pairs,'day','difference_pre_voltage_mV','Days since first eligible diagnostic','Descending − ascending starting voltage (mV)')

md('calibration_story','## The source “1 s” field matches a different sampled time\n\nThe independently calculated 10 ms resistance agrees with the source field within **0.2 mΩ in all 180 episodes** (maximum discrepancy 0.093 mΩ). The independently calculated 1 s resistance agrees in **0 of 180**; its maximum discrepancy is **3.835 mΩ**.\n\nA subsequent diagnostic check found that the field labelled 1 s agrees with the **100 ms** calculation in all 180 episodes (maximum discrepancy 0.095 mΩ). This is consistent with a source naming/index discrepancy, whose upstream cause has not been verified. The analysis retains its original raw-data 1 s definition. The 100 ms comparison is explicitly a post-observation source audit, not a newly selected scientific result.')
cal=[]
for _,r in m.iterrows():
    for name,field in [('10 ms vs labelled 10 ms','error_r10ms_mOhm'),('1 s vs labelled 1 s','error_r1s_mOhm'),('100 ms vs labelled 1 s (audit)','audit_error_source1s_vs100ms')]: cal.append({'comparison':name,'error_mOhm':r[field],'cell':r.cell})
chart('calibration','Source reference-field agreement',pd.DataFrame(cal),'comparison','error_mOhm','Comparison','Absolute discrepancy (mΩ)',None,'boxPlot')
md('timing','Sequence times are nominal source timings. The recorded Unix times span the 210 s sequence and reproduce that lookup; uptime ticks are repeated within an episode and do not independently resolve the millisecond positions. The dictionary also labels current units as Ah in one cell and calls the 60 s long pulse “30 s”; the field definition, current sign and numerical timing table provide the consistent interpretation.')

md('quality_story','## Temperature filtering is strongly stage-dependent\n\nAll 247 selected diagnostic episodes have a complete sequence and pass the other signal checks. The predeclared 24–26 °C mean-temperature window retains 180 and excludes 67: **2 of 122 ascending**, but **65 of 125 descending**. This is a substantial selection limit on the paired-stage analysis. It does not disappear because the nominal operating temperature is 25 °C.\n\nThe next figures include every selected episode, with excluded observations visible. The filter was specified before opening responses; it has not been widened after seeing the result.')
counts=au.groupby(['stage','reason']).size().rename('episodes').reset_index()
chart('quality_counts','Episode eligibility by diagnostic stage',counts,'stage','episodes','Diagnostic stage','Episodes','reason','bar')
manifest['charts'][-1]['settings']['groupMode']='stacked'
quality_wide=counts.pivot(index='stage',columns='reason',values='episodes').fillna(0).reset_index()
snapshot['datasets']['quality_counts']=rows(quality_wide)
manifest['charts'][-1]['encodings']={'x':{'field':'stage','type':'nominal','label':'Diagnostic stage'},'y':{'fields':['eligible','temperature outside 24–26 C'],'type':'quantitative','label':'Episodes'}}
tem=au.copy();starts=m.groupby('cell').timestamp.min().to_dict();tem['day']=tem.apply(lambda r:(r.timestamp-starts[r.cell])/86400,axis=1)
chart('temperature','Recorded diagnostic temperatures',tem,'day','temperature_C','Days since first eligible diagnostic','Episode mean temperature (°C)','stage','scatter')
manifest['charts'][-1]['referenceLines']=[{'axis':'y','value':24,'label':'Lower eligibility bound'},{'axis':'y','value':26,'label':'Upper eligibility bound'}]

md('method','## What was calculated and what remains unresolved\n\n**Measured:** terminal current and voltage; episode-level mean temperature. **Assigned by the source:** diagnostic labels and nominal timing. **Derived here:** centered voltage, timed ΔV/ΔI, finite-rest residuals, segment-aware numerical transfer integrals, chronological pairing and the display-only reciprocal chart.\n\nThe bridge is: physical cell + imposed circuit/thermal conditions → recorded terminal probe → timed response and residual → candidate retained-response relation → ordinary electrical pulse/relaxation interpretation. The step to a complete ARA A/B allocation, parent counterpart or Time coordinate is **unresolved**.\n\nElectrical transfer is integrated separately across the six commanded segments so a pre-switch current sample is not extended into the next segment. The full-sequence trapezoid is saved as a numerical sensitivity. Sampling is sparse between some response landmarks, so these integrals are approximate. No smoothing, capacity/EOL labels or future delivered-energy data enter the calibration.\n\n**Boundary sensitivity:** both short and long subloops remain visible inside the same complete 210 s episode. They differ in duration and prior stimulation; their comparison cannot isolate duration alone. Neither boundary is promoted to an ARA child by this result.')
md('verdicts','## Four separate conclusions\n\n**Measurement fidelity:** the approved terminal-probe cut was retained. Raw timed response is usable for this development calibration, with the reference-label and temperature issues disclosed.\n\n**Recurring geometry:** asymmetric, time-dependent input–response paths and finite relaxation are visible, and effective response changes across the continuing cell’s history. The same external labels contain multiple response times. The normalized plot adds a coordinate expression, not independent evidence.\n\n**Physical interpretation:** these observations are compatible with battery pulse resistance, polarization/relaxation and history-dependent state. Internal mechanisms and a non-overlapping Connection/Time allocation are not isolated by terminal measurements alone.\n\n**Predictive usefulness:** not tested. This stage used no future delivered-energy outcomes. All six opened cells are development material; untouched cells and regimes remain available for a later frozen comparison.')
md('next','## The next decision is the ARA translation of this measured response\n\nThe strongest next step is to inspect the native paths together and select the relation that Dylan recognizes as the intended cut. Preserve the full episode and its prior state. Before a predictive test, state exactly how that relation becomes the proposed ARA coordinates and how it updates a forecast of the next standardized delivered-energy measurement.\n\nUse independently recomputed response features instead of the misleading source 1 s field. Resolve the temperature imbalance and diagnostic-stage ordering before claiming a history-specific effect. Compare a future ARA construction with an ordinary model given the same measurements and history, plus simple persistence references, on untouched physical cells.\n\nThe open questions are whether this terminal cut sufficiently distinguishes receiver state, whether a stable complementary relation can be measured without double counting, and whether the chosen relation survives a new cell and operating regime. A later result may support a useful predictive state without establishing a universal Time mechanism.')
md('provenance','## Source and audit record\n\nData: Matthias Luh and Thomas Blank, *Comprehensive battery aging dataset*, version 2 result data, DOI [10.35097/1969](https://doi.org/10.35097/1969). Source methods: [Scientific Data, 2024](https://www.nature.com/articles/s41597-024-03831-x). Current/voltage pulse records are from cell_plsv2.zip; the local manifest records archive and member SHA-256 hashes.\n\nThe preparation card preserves Dylan’s selection and overlap correction. His confirmation was “Yes, that sounds great. A detailed report with plenty of visuals afterwards would be appreciated too”. The execution specification records the selected cells, temperature window, raw-data calculations and report scope before opening measurements.\n\n**Pivot log:** no identity, dataset, selected cohort or primary observable changed after confirmation. Timing labels were clarified from the schema. The mismatch in the source 1 s field triggered an additional 100 ms comparison, marked as an audit; the original 1 s calculation was retained. No scientific claim status or framework canon was changed.\n\nThe companion files provide the execution specification, analysis code, source manifest, per-episode metrics, quality ledger, stage pairs and selected traces. The report is a local snapshot, with no external data connection.',False)

# Global cell selector only affects diagnostic-detail charts. Cohort/source QA stay visible.
targets=['voltage','centered','short','relax','portrait','response_times','netcharge','residual','paired','pair_voltage','temperature']
manifest['filters']=[{'id':'cell','label':'Cell for detailed probe views','dataset':'input','field':'cell','defaultValue':'P050_1','includeAll':False,'targets':[{'dataset':x,'field':'cell'} for x in targets]}]
artifact={'surface':'report','manifest':manifest,'snapshot':snapshot,'sources':manifest['sources'],'package_info':{'root':'.','manifestPath':'results/artifact.json','snapshotPath':'results/artifact.json'}}
# Visual QA found material native-renderer limitations. Preserve the canonical
# report and replace its chart blocks with standard scientific SVG figures.
replacements={
    'Use the cell selector for the next five figures.':'Use the cell buttons within each of the next five figures.',
    'Individual panels may rescale vertically when changing cells; compare native values and the cohort figures, not panel height.':'Axes are shared across cell choices within each figure. The three charging-cohort history figures also share axes. Time spacing is numeric, so densely sampled switch responses appear close together.',
    'the same selected cell’s latest primary episode':'each selected cell’s latest primary episode',
    'Hover for nominal time and sequence index, and use the time plots above to follow the order:':'Arrows and labelled time landmarks show the acquisition direction; use the time plots above to follow the order:',
    'The two charts below separate signed net charge from the long-rest residual for the selected cell.':'The two charts below separate signed net charge from the long-rest residual. Choose the same cell in each figure to compare them.',
    'The figure shows every eligible pair for the selected cell.':'The figure shows every eligible pair for its selected cell.',
}
for block in manifest['blocks']:
    if block['type']=='markdown':
        for old,new in replacements.items():block['body']=block['body'].replace(old,new)
for i,note in enumerate(notes):
    for old,new in replacements.items():note=note.replace(old,new)
    notes[i]=note
from render_scientific_figures import replace_charts
figure_qa=replace_charts(artifact,ROOT)
figure_qa['native_chart_groups']=1
figure_qa['scientific_svg_groups']=18
(OUT/'figure_rendering.json').write_text(json.dumps(figure_qa,indent=2),encoding='utf-8')
(OUT/'artifact.json').write_text(json.dumps(artifact,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
(ROOT/'BATTERY_CALIBRATION_REPORT.md').write_text('\n\n'.join(notes),encoding='utf-8')
(OUT/'report_plan.json').write_text(json.dumps({'audience':'technical research with plain-language interpretations','delivery':'portable self-contained HTML','figure_groups':figure_qa['figure_groups'],'native_charts':len(manifest['charts']),'sections':[b['id'] for b in manifest['blocks'] if b['type']=='markdown'],'chart_contract':'18 scientific SVG figure groups after native-renderer failure, plus native categorical count chart; actual row sources; native units and descriptive interpretation adjacent; independent per-figure cell controls; cohort remains unfiltered'},indent=2),encoding='utf-8')
print('Charts',len(manifest['charts']),'blocks',len(manifest['blocks']),'snapshot rows',sum(map(len,snapshot['datasets'].values())))
