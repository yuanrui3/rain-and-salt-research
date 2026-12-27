"""Run the entire scoring interface on invented fields only."""
from math import sqrt
import numpy as np
from diagonal import audit
from score import compare,archive,check_patch,independent_decision
from modes import classify


def example():
    x = np.arange(218)[:,None]/217
    def patch(p,r):
        q = np.zeros((218,16,4))
        q[:,:,0] = p
        q[:,:,2] = np.sqrt(1-q[:,:,0]**2)
        q[:,:,3] = .3+r
        return q
    ref = patch(0,0)
    net = patch(.03,.002*x*x)
    lut = patch(.001*x*x,.02)
    records = {}
    for method,field in [('neural',net),('lookup',lut)]:
        rows = []
        for name,s in [('roughness',slice(3,4)),('normal',slice(0,3))]:
            err = field[:,:,s]-ref[:,:,s]
            a,b = [sqrt(audit(err,one)[1][-1]) for one in (False,True)]
            rows.append(f'{method} error {name} {a:.12f} 0 {b:.12f} 0')
        records[method] = '\n'.join(rows)
    return ref,net,lut,records


def reject(f,*args):
    try:
        f(*args)
    except ValueError:
        return
    raise AssertionError('accepted corruption')


def run():
    ref,net,lut,records = example()
    report = compare(ref,net,lut,records)
    assert report.count('table endpoints, network drift')==2
    assert report.count('network endpoints, table drift')==2
    for k,value in [(0,1),(2,-1),(3,.01),(3,1.01),(3,np.nan)]:
        bad = ref.copy()
        bad[0,0,k] = value
        reject(check_patch,bad)
    reject(check_patch,ref[:217])
    src = records['neural']
    for bad in ('',src+'\n'+src,src.replace('normal ','normal nan '),'neural error normal nan 0 0 0'):
        reject(archive,bad,'neural','normal','all')
    reject(compare,ref,net,lut,{**records,'neural':'neural error normal 1 0 0 0'})
    for x in (-1,-1e-14,0,1e-14,1):
        for y in (-1,-1e-14,0,1e-14,1):
            assert independent_decision(x,y)==classify(x,y)
    print('PASS invented reversals, 11 malformed inputs and 25 threshold decisions')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
