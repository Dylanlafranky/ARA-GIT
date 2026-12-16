"""Extra resolution checks for two values close to the broad band edges."""
from argparse import ArgumentParser
from power import solve,Trace,SPECS,peak,inspect,trough
from pathlib import Path
import json

def test(out):
    a={}
    nm,steps=SPECS[192]
    for n,p in [(3,20),(4,15)]:
        tr=Trace(solve(n,p,0,192,nm),.10,steps)
        y=trough(tr)
        assert tr.err<1e-5
        if n==3:
            half=next(r for r in inspect(tr,y) if r['half']==3 and r['offset_turn']==0)
            a['N03P20M000_swap_spring']=half['swap_spring']
        else:
            event=peak(tr,y,5,0,steps)
            assert event['balance_error']<1e-5
            a['N04P15M000_peak_spring']=event['peak_spring']
    print(a)
    (out/'edge192.json').write_text(json.dumps(a,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('output',type=Path)
    test(p.parse_args().output)
