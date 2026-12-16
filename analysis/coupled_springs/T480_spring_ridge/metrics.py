"""Score the predeclared handovers. Empty event fields remain absent."""
from plan import read
from statistics import mean,median
from collections import defaultdict
SOURCE='N08P15M005'
def load(out,mesh):
    rows=read(out/f'mesh{mesh}.csv')
    return [{k:(x if k=='case' else (float(x) if x else None)) for k,x in r.items()} for r in rows]
def diff(a,b):
    return None if a is None or b is None else a-b
def within(y,goal=0):
    return y is not None and abs(y-goal)<=.1
def stats(xs):
    v=[x for x in xs if x is not None]
    return dict(n=len(v),mean=mean(v),median=median(v),mae=mean(map(abs,v)),lo=min(v),hi=max(v)) if v else dict(n=0)
def by(rows,k='case'):
    groups=defaultdict(list)
    for r in rows:
        groups[r[k]].append(r)
    return groups
def features(r):
    d=diff(r['H'],r['V'])
    flags={}
    flags['match']=within(d)
    flags['later']=d is not None and d>0
    for field in ('L05','L001','second','same'):
        flags[field+'_match']=within(diff(r[field],r['V']))
    flags['point_match']=within(diff(r['H'],r['point']))
    alarm=diff(r['H'],r['alert'])
    move=diff(r['H'],r['same'])
    flags['warning']=alarm is not None and 0<alarm<=.1
    flags['travel']=move is not None and move>0 and within(move,1)
    for k in ('V','H'):
        flags[k+'_active']=r[k] is not None and r[k+'_L']*r[k+'_R']<0 and min(abs(r[k+'_L']),abs(r[k+'_R']))>.01
        flags[k+'_balance']=flags[k+'_active'] and within(r[k+'_imbalance'])
    for k in ('V','H','B','first'):
        for label in ('spring','pair','next'):
            flags[k+'_'+label+'_ridge']=within(r[k+'_'+label],1)
    for k in ('clock_x','half_time_x'):
        flags[k+'_ridge']=within(r[k],1)
    return flags

def score_row(r):
    d=diff(r['H'],r['V'])
    own=diff(r['H'],r['same'])
    return dict(**r,delay_tau=d,delay_ms=d*r['tau_ms'] if d is not None else None,
                warning_lead_tau=diff(r['H'],r['alert']),wave_lead_tau=own,
                wave_error_tau=diff(own,1),B_delay_tau=diff(r['B'],r['ridge_tau']),
                **{k:int(v) for k,v in features(r).items()})

def fractions(rr,flag):
    groups=by(rr)
    counts=[sum(r[flag] for r in g) for g in groups.values()]
    rates=[n/len(g) for n,g in zip(counts,groups.values())]
    return dict(hits=sum(counts),total=len(rr),settings=len(groups),passed=sum(f>=.75 for f in rates),
                avg_fraction=mean(rates),gate=mean(f>=.75 for f in rates)>=.75)

def report(rr):
    central=[r for r in rr if r['central']]
    q={k:fractions(rr,k) for k in ('match','second_match','same_match','L05_match',
        'L001_match','point_match','warning','travel','V_balance','H_balance',
        'H_next_ridge','H_pair_ridge','B_pair_ridge','first_pair_ridge')}
    q['available']={k:sum(r[k] is not None for r in rr) for k in
                     ('V','H','delay_tau','alert','warning_lead_tau','wave_lead_tau','point','B')}
    q['later']=sum(r['later'] for r in rr)
    q['delay']=stats(r['delay_tau'] for r in rr)
    q['half_pct_at_V']=stats(r['V_next_half']*50 for r in rr if r['V'] is not None)
    q['successful_warning_lead']=stats(r['warning_lead_tau'] for r in rr if r['warning'])
    q['successful_wave_lead']=stats(r['wave_lead_tau'] for r in rr if r['travel'])
    q['alarm_not_early']=sum(r['warning_lead_tau'] is not None and r['warning_lead_tau']<=0 for r in rr)
    q['H_net']=stats(r['H_net'] for r in rr)
    q['V_net']=stats(r['V_net'] for r in rr)
    q['H_active']=sum(r['H_active'] for r in rr)
    q['H_balance_at_matches']=sum(r['match']*r['H_balance'] for r in rr)
    q['speed_advance_gate']=q['warning']['gate'] and q['warning']['hits']>q['travel']['hits']
    q['centres']={k:fractions(central,k) for k in ('V_spring_ridge','H_spring_ridge','B_spring_ridge',
        'B_pair_ridge','first_spring_ridge','clock_x_ridge','half_time_x_ridge')}
    q['centre_readings']={k:stats(r[k] for r in central) for k in
        ('V_spring','H_spring','B_spring','B_pair','first_spring','clock_x','half_time_x','B_delay_tau')}
    q['B_equal_pair_x']=stats(r['B_pair'] for r in rr)
    shared=[r for r in central if all(r[k] is not None for k in ('B','clock_x','ridge_tau'))]
    clocks={'exchange':lambda r:r['B'],'uniform':lambda r:r['turns']/2,'half_elapsed':lambda r:r['end_tau']/2}
    q['time_errors']={k:stats(f(r)-r['ridge_tau'] for r in shared) for k,f in clocks.items()}
    q['x_errors']={k:stats(r[label]-1 for r in shared) for k,label in
                   [('exchange','B_spring'),('uniform','clock_x'),('half_elapsed','half_time_x')]}
    q['B_faster_clock']=bool(shared) and all(q['time_errors']['exchange']['mae']<q['time_errors'][k]['mae']
                                             for k in ('uniform','half_elapsed'))
    return q
