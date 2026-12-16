"""Record mesh sensitivity and request selective refinement with the same model."""
from pathlib import Path
from argparse import ArgumentParser
from plan import save
from metrics import load,score_row

def compare(out,lo,hi):
    def index(m):
        return {(r['case'],r['width'],r['coil']):score_row(r) for r in load(out,m)}
    left,right=index(lo),index(hi)
    rows=[]
    for key,b in right.items():
        a=left[key]
        main=['H','V','delay_tau']
        if b['central']:
            main+=['B','B_spring','H_spring','V_spring','ridge_tau']
        event=['H','V','delay_tau','B','first','point','L001','L05','second','same','alert','ridge_tau']
        bound=['H_spring','V_spring','B_spring']
        primary=['match','H_balance','H_next_ridge','H_pair_ridge','warning','travel','B_pair_ridge']
        if b['central']:
            primary+=['V_spring_ridge','H_spring_ridge','B_spring_ridge','clock_x_ridge','half_time_x_ridge']
        issue=[]
        delta={}
        for k in event+bound:
            v=abs(a[k]-b[k]) if None not in (a[k],b[k]) else None
            delta[k+'_diff']=v
            if k in main:
                if (a[k] is None)!=(b[k] is None):
                    issue.append(k+'_availability')
                elif v is not None and v>(.02 if k in event else .005):
                    issue.append(k+'_shift')
        issue.extend(k+'_flip' for k in primary if a[k]!=b[k])
        rows.append(dict(case=key[0],width=key[1],coil=int(key[2]),flags=' '.join(issue),**delta))
    return rows

if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('lo',type=int)
    parser.add_argument('hi',type=int)
    a=parser.parse_args()
    rows=compare(a.out,a.lo,a.hi)
    save(a.out/f'comparison{a.lo}_{a.hi}.csv',rows)
    names=sorted({r['case'] for r in rows if r['flags']})
    print(len(names),'settings flagged')
    print(' '.join(names))
