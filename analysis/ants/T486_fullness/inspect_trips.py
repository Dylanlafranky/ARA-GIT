"""After-score decomposition of the predeclared bands. Row position is never a predictor."""
from forecast import *
from collections import Counter

def inspect(out):
    data=[r for r in read(out/'events.csv') if r['mode']=='all']
    probs={r['row']:r for r in read(out/'probabilities.csv') if r['mode']=='all'}
    checks=[]
    for scope in ('all','has_indexed_successor','last_listed'):
        for ex in (*EXPS,'pooled'):
            rows=[r for r in data if (r['exp']==ex or ex=='pooled') and
                  (scope=='all' or bool(r['from_next_bin'])==(scope=='has_indexed_successor'))]
            for name in ('below','near','above','total'):
                subset=[r for r in rows if name=='total' or name==(
                    'below' if float(r['x'])<.9 else 'above' if float(r['x'])>1.1 else 'near')]
                counts=Counter(r['actual'] for r in subset)
                net=counts['inward']-counts['outward']
                rec=dict(scope=scope,exp=ex,band=name,n=len(subset),**{d:counts[d] for d in CLASSES},
                         net=net,net_rate=net/len(subset),time_s=np.mean([float(r['time']) for r in subset]))
                for m in ('ant','pair','ara'):
                    proj=[float(probs[r['row']][m+'_inward'])-float(probs[r['row']][m+'_outward']) for r in subset]
                    rec[m+'_net_rate']=np.mean(proj)
                checks.append(rec)
                if ex=='pooled':
                    print(scope,name,len(subset),*(counts[s] for s in CLASSES),net,
                          *[round(rec[k],3) for k in ('net_rate','ant_net_rate','pair_net_rate','ara_net_rate')])
    save(out/'trip_check.csv',checks)


if __name__=='__main__':
    inspect(Path(sys.argv[1]))
