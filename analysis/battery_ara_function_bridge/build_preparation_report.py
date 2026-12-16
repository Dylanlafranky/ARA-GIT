"""Build T476's unrun preparation report. Does not read battery measurements."""
from pathlib import Path
from datetime import datetime, timezone
from io import StringIO
import hashlib, json, re, sqlite3, csv
from extract import DEV, TEST
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'; FIG=ROOT/'figures'
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
if (OUT/'summary.json').exists():
    raise RuntimeError('Empirical summary exists: do not replace its report with a preparation report')
if (ROOT/'sources/cell_eocv2.zip').exists():
    raise RuntimeError('Source archive now exists: reassess access status before publishing a blocked report')
synthetic=json.loads((OUT/'synthetic_checks.json').read_text())
freeze=json.loads((ROOT/'CODE_FREEZE.json').read_text(encoding='utf-8-sig'))
hash_checks=[{'file':r['file'],'unchanged':hashlib.sha256((ROOT/r['file']).read_bytes()).hexdigest()==r['sha256']} for r in freeze['files']]
assert all(x['unchanged'] for x in hash_checks)
stamp=datetime.now(timezone.utc).isoformat()
status={'test':'T476','updated_utc':stamp,'status':'REGISTERED — PENDING SOURCE ACCESS',
        'empirical_run_completed':False,'empirical_verdict':None,
        'archive_acquired':False,'new_measurement_members_opened':0,
        'synthetic_checks_passed':sum(x['pass'] for x in synthetic['checks']),
        'synthetic_checks_total':len(synthetic['checks']),
        'frozen_scientific_files':hash_checks,
        'source_terms':'Accepted after explicit user approval; no verified download',
        'blocker':'Official download attempts returned zero-byte timeouts / HTTP 502; browser download did not yield an archive',
        'next_input':'Verified cell_eocv2.zip, 93167507 bytes, publisher MD5 b4f42914c8eaf176fd47e33e6f112d7c'}
(OUT/'preparation_status.json').write_text(json.dumps(status,indent=2),encoding='utf-8')

BLUE,ORANGE,INK,BG,GRID='#0072b2','#d55e00','#202733','#ffffff','#d8dde3'
plt.rcParams.update({'svg.fonttype':'none','font.family':'DejaVu Sans','font.size':11,'text.color':INK})
def box(ax,x,y,w,h,label,color=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.035,rounding_size=0.06',facecolor=BG,edgecolor=color,lw=1.5))
    ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=11,linespacing=1.5)
def arrow(ax,a,b,color=INK):
    ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':color,'lw':1.4})
def export(fig,key):
    fig.savefig(FIG/f'{key}.png',dpi=140,facecolor=BG)
    buffer=StringIO();fig.savefig(buffer,format='svg',facecolor=BG,metadata={'Date':None});plt.close(fig)
    svg=buffer.getvalue();svg=svg[svg.index('<svg'):]
    (FIG/f'{key}.svg').write_text(svg,encoding='utf-8')
    svg=re.sub(r'width="[^"]+" height="[^"]+"','width="100%"',svg,count=1)
    for a,b in [(BG,'var(--bg)'),(INK,'var(--ink)'),(GRID,'var(--grid)'),(BLUE,'var(--blue)'),(ORANGE,'var(--orange)')]:svg=svg.replace(a,b)
    return svg

fig,ax=plt.subplots(figsize=(11,5.1));fig.subplots_adjust(left=.02,right=.98,bottom=.02,top=.98)
ax.set(xlim=(0,10),ylim=(0,5));ax.axis('off')
box(ax,.45,4.1,9.1,.7,'Continuing battery — the same parent identity',INK)
box(ax,.45,2.65,4.25,.95,'Smaller diagnostic view\nComplete response + four-check history',BLUE)
box(ax,5.3,2.65,4.25,.95,'Separately measured function\nDelivered energy in Wh',ORANGE)
arrow(ax,(2.55,4.1),(2.55,3.65),BLUE);arrow(ax,(7.45,4.1),(7.45,3.65),ORANGE)
ax.text(2.55,2.36,'Signed change · displacement · historical excess',ha='center',fontsize=9.5)
ax.text(7.45,2.36,'Candidate function witness; phase unassigned',ha='center',fontsize=9.5)
box(ax,2.4,1.04,5.2,.8,'Combined information → next-check energy forecast',INK)
arrow(ax,(2.55,2.1),(3.55,1.9),BLUE);arrow(ax,(7.45,2.1),(6.45,1.9),ORANGE)
ax.text(5,.49,'Compare with each view alone, ordinary history and simple function forecasts.',ha='center',fontsize=10)
ax.text(5,.12,'SCHEMATIC: relations and roles, not a measured physical shape.',ha='center',fontsize=9)
cut_svg=export(fig,'approved_cut')

fig,ax=plt.subplots(figsize=(11,4.6));fig.subplots_adjust(left=.03,right=.97,bottom=.03,top=.96)
ax.set(xlim=(0,10),ylim=(0,4.4));ax.axis('off')
ax.plot([.5,9.5],[2.35,2.35],color=INK,lw=1.5)
ax.axvline(6.4,ymin=.33,ymax=.9,color=INK,lw=1,ls='--')
ax.text(6.4,4.14,'Forecast origin',ha='center',weight='bold')
ax.text(2.6,3.75,'Information available here',ha='center',color=BLUE)
ax.text(8.35,3.75,'Withheld outcome',ha='center',color=ORANGE)
for x,label in [(1.05,'j−3'),(2.1,'j−2'),(3.15,'j−1'),(5.85,'j')]:
    ax.plot(x,2.35,'o',ms=8,color=BLUE);ax.text(x,2.7,label,ha='center')
ax.plot(4.65,2.35,'s',ms=9,color=ORANGE)
ax.text(4.65,1.7,'Current function\ncompleted first',ha='center',fontsize=10)
ax.text(5.86,3.2,'Current pulse\ncompleted',ha='center',fontsize=10)
ax.plot(8.65,2.35,'s',ms=10,mfc=BG,mec=ORANGE,mew=1.8)
ax.text(8.65,1.7,'Next standard\ndischarge energy',ha='center',fontsize=10)
ax.text(2,1.7,'Earlier complete\npulse responses',ha='center',fontsize=10)
ax.text(4.9,.78,'Training may use development outcomes observed before this forecast origin only.',ha='center',fontsize=10)
ax.text(4.9,.2,'ORDER DIAGRAM: illustrative spacing. Actual timestamps and gaps remain in the analysis.',ha='center',fontsize=9)
timeline_svg=export(fig,'forecast_information_boundary')

title='Battery ARA function bridge — prepared, awaiting data'
sources=[
 {'id':'protocol','label':'T476 approved and frozen scientific protocol','path':'FROZEN_PROTOCOL_T476.md'},
 {'id':'access','label':'Source access and preparation status','path':'results/preparation_status.json'},
 {'id':'synthetic','label':'Constructed-array implementation checks','path':'results/synthetic_checks.json',
  'query':{'language':'python','engine':'Python / NumPy','code':(ROOT/'forecast.py').read_text(),
           'description':'synthetic() only; no real battery archive or predictive outcome used.',
           'tables_used':['synthetic_checks.json'],'filters':['Constructed arrays only']}},
 {'id':'rights','label':'Luh–Blank v2 source attribution and licence','path':'SOURCE_RIGHTS.md','url':'https://doi.org/10.35097/1969'}]
membership=[(c,'Development') for c in DEV]+[(c,'Reserved transfer') for c in TEST]
with (OUT/'registered_cells.csv').open('w',newline='',encoding='utf-8') as f:
    writer=csv.writer(f);writer.writerow(['cell','role']);writer.writerows(membership)
cohort_sql='SELECT role, COUNT(*) AS "Planned cells" FROM registered_cells GROUP BY role ORDER BY role'
with sqlite3.connect(':memory:') as connection:
    connection.execute('CREATE TABLE registered_cells(cell TEXT, role TEXT)')
    connection.executemany('INSERT INTO registered_cells VALUES (?,?)',membership)
    cohort_rows=[{'role':r[0],'Planned cells':r[1]} for r in connection.execute(cohort_sql)]
sources.append({'id':'cohort','label':'Registered cell allocation from frozen extraction definitions',
 'path':'results/registered_cells.csv',
 'query':{'language':'sql','engine':'SQLite','sql':cohort_sql,
          'description':'Actual count of the nine cell identifiers declared in frozen extract.py. Planned membership only; no battery outcome records used.',
          'tables_used':['registered_cells'],'filters':['Frozen P050/P051/P052 replicas 1/2 for development and 3 for transfer']}})
manifest={'version':1,'surface':'report','title':title,'description':'T476 · Preparation record · No new empirical result',
          'generatedAt':stamp,'charts':[],'tables':[],'cards':[],'blocks':[],'sources':sources}
notes=[]
def md(key,body,source=None):
    block={'id':key,'type':'markdown','body':body}
    if source:block['sourceId']=source
    manifest['blocks'].append(block);notes.append(body)
def schematic(key,svg,caption):
    css='''<style>:root{--bg:#ffffff;--ink:#202733;--grid:#d8dde3;--blue:#0072b2;--orange:#d55e00;color-scheme:light dark}body{margin:0;color:var(--ink);background:var(--bg);font:14px/1.5 system-ui}svg{display:block;width:100%;height:auto}p{margin:8px 12px}@media(prefers-color-scheme:dark){:root{--bg:#171717;--ink:#e5e7eb;--grid:#454545;--blue:#56b4e9;--orange:#ff9b69}}</style>'''
    manifest['blocks'].append({'id':key,'type':'html','body':css+svg+'<p>'+caption+'</p>','layout':'full','sourceId':'protocol'})
    notes.append(f'![{caption}](figures/{key}.svg)')

md('title','# '+title+'\n\n9 September 2026 · T476 · Preparation and access record')
md('summary','## The test is prepared; the new measurements are unavailable\n\n**No empirical prediction has been run.** The approved protocol and scientific code are frozen, and all eight constructed-array implementation checks pass. The public archive containing the separately measured energy-delivery records has not been acquired: official requests returned timeouts or HTTP 502, and the browser route did not yield a completed download.\n\nThis is an access limitation. It supplies no positive or negative result about ARA. The previous battery response-history analysis remains a separate completed study; this report does not repeat its observations as new evidence.','access')
md('cut','## One continuing battery, two measured views\n\nThe battery remains the parent identity. Each complete terminal pulse response is a smaller diagnostic view, observed at the approved nominal 50% charge state and around 25 °C. Its history preserves the complete response shapes, signed changes and historical **R_AB = travelled route − direct displacement**. These path quantities are in millivolts under the fixed waveform metric.\n\nThe additional view is a standardized full-discharge measurement of delivered energy, in watt-hours. It is a candidate witness of the parent’s function. It is not assigned as Parent B or Time. The diagram shows the approved measurement relation; it does not claim that a physical Time sphere or pole has been located.','protocol')
schematic('approved_cut',cut_svg,'Approved relation: preserve the parent identity and compare its response history with independently measured function.')
md('order','## The next result must remain in the future\n\nThe current independent discharge result must finish before the current diagnostic pulse. The forecast starts after that pulse finishes and targets the next valid standardized discharge check, 7–70 days later. Only past information enters the forecast, including the actual earlier sampling gaps. The realized future gap is not supplied as an input.\n\nAt every forecast origin, training also excludes development outcomes that had not yet occurred. Thus the calendar ordering applies across cells as well as within the target cell. The diagram illustrates this boundary; its spacing is not measured elapsed time.','protocol')
schematic('forecast_information_boundary',timeline_svg,'Chronology of permitted inputs and the withheld target. Four complete pulse states form the fixed history window.')
md('comparison','## The comparison asks what each view adds\n\nSix development cells provide the training records; three reserved replicas provide the transfer check. The readout is the same regularized regression family for the current response, response plus ARA history, response plus current function, their combination, and ordinary full-waveform history. Persistence and recent-function trend provide simple comparisons. This tests predictive information in the representation; the regression is not a derived ARA equation of motion.\n\nThe combined model must improve equal-cell mean RMSE by at least 5% against history-only, current-function, persistence and recent-function trend, winning in at least two of three cells for each comparison. It must also remain within 2% of ordinary history. These are declared practical thresholds, not geometric constants.\n\nEach reserved cell needs at least six common eligible forecast origins. Wrong-order history and five fixed target-shuffle controls remain part of the result. The report will separate the gain from adding function from the gain from adding ARA history; a combined win alone does not identify which addition mattered.','protocol')
check_table='| Instrument check | Result |\n|---|---|\n'+'\n'.join('| '+x['check']+' | '+('Pass' if x['pass'] else 'Fail')+' |' for x in synthetic['checks'])
md('checks','## The arithmetic checks pass; physical interpretation remains open\n\nThe eight checks below use constructed arrays. They establish specific numerical behaviour and test parts of the information boundary. They do not show that real battery data meet the source filters, that forecasts work, or that excess path length measures physical memory, damage or Time.\n\n'+check_table+'\n\nPositive path excess can arise from simulated noise around an unchanged latent state. The check deliberately preserves that counterexample. Source matching, real-data forecasts and post-result validation remain unrun.','synthetic')
md('access_details','## The missing input is the independent function archive\n\nThe pulse archive and source schema are already available from the prior study. The additional **cell_eocv2.zip** archive is expected to contain the separate full-discharge records. Its published size and checksum were found in the saved repository metadata and are now required before extraction.\n\nThe data-user terms were accepted after Dylan explicitly approved them. No account, payment or ARA upload was involved. The download still failed from this environment; that does not establish that the repository is unavailable to everyone.\n\nPulse-derived energy, estimated capacity and state of health will not be substituted for the approved independent delivered-energy channel. The experiment remains registered while that channel is unavailable.','access')
md('boundaries','## The bridge is specified, and its empirical link is still unmeasured\n\n**Planned bridge:** continuing cell → terminal response and separate discharge record → fixed waveform/history coordinates and delivered Wh → approved child diagnostic and candidate parent-function witness → next-check forecast → comparison on reserved identities.\n\n**Geometry outcome:** no new geometry from the function or transfer data has been measured in T476. **Forecast outcome:** unrun. **Pivot log:** no material change of the approved identity, cut, observable, time order, target or gates. The added publisher-checksum check concerns file integrity only.\n\nEven if the eventual comparison succeeds, three cells would provide preliminary evidence for this local representation. It would not locate the larger Time parent near gravity, prove an independent Parent B, or establish a general generative foundation. The relationship between local diagnostic history and physical Connection/Time remains a separate open question.','protocol')
md('next','## Resume with the same archive and the same question\n\nOnce the exact published archive is accessible, verify its integrity, inspect development measurement quality, and then run the preserved transfer procedure. Source or adapter defects must be recorded before opening transfer outcomes. The frozen scientific files are unchanged at this preparation checkpoint.\n\nThe completed report will begin with the actual response and function geometry, then show forecast trajectories, comparisons, controls and uncertainty. Those sections cannot be populated honestly until the new measurements are available. Dylan’s interpretation of those future results is pending.','access')
md('credit','## Source credit\n\nMatthias Luh and Thomas Blank (2024), *Comprehensive battery aging dataset: capacity and impedance fade measurements of a lithium-ion NMC/C-SiO cell [dataset – version 2: result data]*, Karlsruhe Institute of Technology, [DOI 10.35097/1969](https://doi.org/10.35097/1969), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The source is supplied without warranties under the licence’s terms.\n\nThe planned selections, transformations, forecasting methods, schematic figures and ARA interpretations are our work. The source authors and KIT have not endorsed them. Full rights and access records accompany this report.','rights')

artifact={'surface':'report','manifest':manifest,
          'snapshot':{'version':1,'status':'ready','generatedAt':stamp,'datasets':{'synthetic_checks':synthetic['checks'],
                     'planned_cohort':cohort_rows}},
          'sources':sources,'package_info':{'root':'.','manifestPath':'results/artifact.json','snapshotPath':'results/artifact.json'}}
manifest['charts'].append({'id':'planned_cohort','title':'Registered cohort allocation',
 'description':'Planned physical identities; no eligible forecast counts have been measured.',
 'showDescription':True,'type':'bar','dataset':'planned_cohort','sourceId':'cohort','layout':'full',
 'xAxisTitle':'Role in the frozen comparison','yAxisTitle':'Planned physical cells',
 'encodings':{'x':{'field':'role','type':'nominal'},'y':{'field':'Planned cells','type':'quantitative'}},
 'settings':{'sort':'none'},'palette':{'kind':'categorical'},'maxRows':2})
at=next(i for i,b in enumerate(manifest['blocks']) if b['id']=='checks')
manifest['blocks'].insert(at,{'id':'cohort_chart','type':'chart','chartId':'planned_cohort','layout':'full'})
(OUT/'artifact.json').write_text(json.dumps(artifact,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf-8')
(ROOT/'PREPARATION_REPORT.md').write_text('\n\n'.join(notes),encoding='utf-8')
(OUT/'preparation_report_plan.json').write_text(json.dumps({'audience':'technical','delivery':'portable local HTML',
 'required_structure':'title; summary; defined cut and order with schematic visuals; dedicated comparison design; synthetic validation and limits; next step and open questions',
 'omitted_empirical_visuals':'No new archive acquired. No real-data curves or scores exist; do not create placeholder results.',
 'visuals':'Two non-quantitative Matplotlib SVG schematics, each with adjacent interpretation. Synthetic checks are a categorical audit table.',
 'full_empirical_plan':'REPORT_PLAN.md'},indent=2),encoding='utf-8')
print(json.dumps(status,indent=2))
