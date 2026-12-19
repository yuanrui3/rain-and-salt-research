"""Sensitivity to two-second labels. Estimates and observed bytes remain fixed."""
from pathlib import Path
import sys
import numpy as np
import audit

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'inverse-cost'))
import compare as comp
from compare import base

HISTORY, LAST = 'history 4096', 'last 4096'


def stepped_path(start, blocks, post, truth):
    def advance(z, block):
        # Interleave the true site at column 1 only on the reference path.
        events = np.empty((*truth.shape,11))
        events[...,0] = block[:,0,None]
        events[...,1] = truth
        events[...,2:] = block[:,None,1:]
        return base.advance(z.reshape(-1,2),events.reshape(-1,11),2.).reshape(z.shape)
    state = np.broadcast_to(start,(*truth.shape,2))
    for event in blocks:
        state = advance(state,event)
    wet, dry, end = post
    paths = [advance(advance(advance(state,left),right),end)
             for left,right in [(wet,dry),(dry,wet)]]
    return np.stack(paths,axis=2)


def archived(scores,calm):
    comp.check_public(scores,calm)
    report = (HERE.parent/'inverse-cost'/'results.txt').read_text()
    part = report.split('\nCalm\n' if calm else '\nWind\n')[1].splitlines()
    for line, (label, values) in zip(part[1:7],scores.items(),strict=True):
        assert line[:16].strip()==label
        np.testing.assert_allclose(values.mean(0),np.fromstring(line[16:],sep=' '),
                                   rtol=0,atol=5.001e-9)


def summarize(scores, reference, calm):
    print(reference)
    print('method          '+' '.join(f'{s:>12}' for s in comp.LABELS))
    for method, val in scores.items():
        print(f'{method:15} '+' '.join(f'{x:12.9f}' for x in val.mean(0)))
    for k in (128,4096):
        if calm:
            np.testing.assert_array_equal(scores[f'last {k}'],scores[f'history {k}'])
    advantage = np.array([np.mean(scores[c][:,0]-scores[HISTORY][:,0])
                          for c in (LAST,'fixed')])
    print('Thickness gain vs last, fixed',*(f'{x:+.9f}' for x in advantage))
    return advantage


def run(start, pre, post, truth, table, calm):
    print('Calm' if calm else 'Wind')
    blocks=pre.copy()
    if calm:
        blocks[:,:,6]=0.
    _,observations = comp.prefix(start,blocks,truth)
    estimates = comp.fit(start,blocks,observations)
    if calm:
        for k in (128,4096):
            for method in ('last','history'):
                assert np.all(estimates[f'{method} {k}'] == .5-.5/k)
    estimates['known']=truth
    predicted = {key:comp.replay(start,blocks,post,site)
                 for key,site in estimates.items()}
    for x in predicted.values():
        x.setflags(write=False)
    exact = comp.replay(start,blocks,post,truth)
    np.testing.assert_array_equal(exact,predicted['known'])
    stepped = stepped_path(start,blocks,post,truth)
    a,b = [comp.measure(predicted,t,table) for t in (exact,stepped)]
    assert (a['known'][:,:2]==0.).all()
    archived(a,calm)
    n=audit.verify(start,blocks,post,truth,stepped,predicted[HISTORY],b[HISTORY])
    print('Independent scalar paths',n,'and all dense-history physical scores passed')
    d = summarize(a,'Continuous',calm)
    e = summarize(b,'Two seconds',calm)
    print('Changes in thickness and order MAE, stepped minus continuous')
    for key in a:
        print(f'{key:15}',*(f'{x:+.9f}' for x in (b[key][:,:2]-a[key][:,:2]).mean(0)))
    old,new = map(base.packed,(exact,stepped))
    def support(byte):
        return base.smooth((byte[...,0].astype(float)/255-.04)/.90) > 0.
    print('Target branches',old[...,0].size,'changed cover, frost, support',
          np.sum(old[...,0]!=new[...,0]),np.sum(old[...,2]!=new[...,2]),
          np.sum(support(old)!=support(new)))
    if calm:
        assert d[0]==e[0]==0.
        return
    delta = a[HISTORY][:,0]-a[LAST][:,0]
    idx = np.random.default_rng(41904).integers(0,len(delta),(5000,len(delta)))
    lo,hi = np.quantile(delta[idx].mean(1),(.025,.975))
    pct = d[0]/a[LAST][:,0].mean()
    rough = (a[LAST][:,2]-a[HISTORY][:,2]).mean()
    print('History minus last continuous thickness 95% interval',f'{lo:+.9f}',f'{hi:+.9f}')
    print('Fractional improvement and neural roughness gain',f'{pct:.9f}',f'{rough:+.9f}')
    print('Both gains retained under two-second labels',bool((e>0).all()))
    print('Dense history training screen',bool(d[0]>=.005 and pct>=.1 and d[1]>0
                                              and hi<0 and rough>0 and (e>0).all()))


def main():
    if not __debug__:
        raise RuntimeError('Keep verification assertions enabled')
    start,pre,post=base.weather()
    assert len(start)==96 and np.array_equal(comp.SITES,(8*np.arange(16)+5)/128)
    assert all(not np.isin(grid,comp.SITES).any() for grid in comp.GRIDS[1:])
    truth=np.broadcast_to(comp.SITES,(len(start),16))
    x,y=comp.trial.training()
    table=comp.trial.fit(x,y)
    comp.trial.verify(x,y,table,base.MODEL)
    print('Only training weather. All lengths in mm, angles in degrees.')
    for calm in (True,False):
        run(start[:,:1],pre,post,truth,table,calm)


if __name__=='__main__':
    main()
