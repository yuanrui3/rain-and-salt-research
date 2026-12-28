"""Trace coarse roughness metrics from physical endpoints, with no refit."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from math import floor,fsum,sqrt
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'penalties'))
from study import inputs
import ice

PLAN='3716ea38f5204302a76e8f5418db98600b5712b9d32ea2687f35f803d7b93f4b'
UV=np.array([(u/8,v/8) for u in (1,3,5,7) for v in (1,3,5,7)])

def smooth(x):
    a=min(max(x,0.),1.)
    return a*a*(3-2*a)

def codes(state):
    heat,rime=map(float,state)
    mm=max(0.,-heat)
    return floor(255*smooth(mm/1.25)+.5),floor(255*(.85*rime*smooth(mm/1.6))+.5)

def metrics(errors):
    # Rows are wet early, dry early, wet late, dry late residuals at one site.
    endpoint=[[],[]]
    contrast=[[],[]]
    drift=[]
    for a,b,c,d in errors:
        endpoint[0].extend([abs(a),abs(b)])
        endpoint[1].extend([abs(c),abs(d)])
        contrast[0].append(abs(a-b))
        contrast[1].append(abs(c-d))
        drift.append(((c-d)-(a-b))**2)
    def mean(v):
        return fsum(v)/len(v)
    return [(mean(p),mean(q)) for p,q in zip(endpoint,contrast,strict=True)],sqrt(mean(drift))

def replay():
    with redirect_stdout(StringIO()):
        _,_,truth,_,controls=inputs()
    q=controls['coarse']
    assert truth.shape==(164,2,2) and q.shape==(164,4,2)
    weights=ice.load_model()
    rows=[]
    changed=0
    for ref,est in zip(truth,q,strict=True):
        residuals=[]
        for j in range(4):
            cover,true=codes(ref[j%2])
            gate=smooth((cover/255-.04)/.90)
            _,pred=codes(est[j])
            if j>=2:
                changed+=int(pred!=codes(est[j-2])[1])
            def values(code,method):
                return ice.evaluate(UV,code/255,100,gate,weights,method)[:,3]
            residuals.append(values(pred,'neural')-values(true,'reference'))
        rows.extend(zip(*residuals,strict=True))
    assert len(rows)==164*16
    each,drift=metrics(rows)
    scores=each+[tuple(fsum(v)/2 for v in zip(*each,strict=True))]
    return scores,changed,drift

def main():
    assert __debug__ and sha256((HERE/'ReaderCoarsePlan.md').read_bytes()).hexdigest()==PLAN
    scores,changed,drift=replay()
    archive=[r.split() for r in (ROOT/'penalties/weather.txt').read_text().splitlines()]
    header,=[r for r in archive if r[:3]==['errors','method','time']]
    assert changed==0 and drift==0
    print('coarse schedules frost_changes',changed,'roughness_contrast_drift',drift)
    print('schedule endpoint_MAE contrast_MAE')
    for time,values in zip(('early','late','average'),scores,strict=True):
        row,=[r for r in archive if r[:3]==['errors','coarse',time]]
        formatted=[f'{v:.11f}' for v in values]
        assert formatted==[row[header.index(k)] for k in ('rough','rough_order')]
        print(time,*formatted)

if __name__=='__main__':
    main()
