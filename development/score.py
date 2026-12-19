"""Compare both physical fits and both registered materials on a fixed split."""
from pathlib import Path
import io
import contextlib
import hashlib
import sys
import numpy as np
import generator
import checks

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'integration'))
import replay
from replay import comp, base, HISTORY, LAST, audit

CHEAP='history 128'


def record_hash(objects):
    digest=hashlib.sha256()
    for arr in objects:
        data=np.ascontiguousarray(arr,dtype='<f8')
        digest.update(str(data.shape).encode('ascii'))
        digest.update(data.tobytes())
    return digest.hexdigest()


def decisions(delta, fraction, upper, nominal, rough, stepped):
    return bool(delta>=.005 and fraction>=.1 and upper<0 and nominal>0
                and rough>0 and np.all(stepped>0))


def margins(upper):
    assert upper.shape==(6,) and np.isfinite(upper).all()
    return upper<comp.MARGINS


def report_wind(primary,alternate):
    history = primary[HISTORY]
    last = primary[LAST]
    diff = history[:,0]-last[:,0]
    draws = np.random.default_rng(41904).integers(0,96,(5000,96))
    lo,hi = np.quantile(diff[draws].mean(1),(.025,.975))
    checks.check_history(diff, (lo, hi))
    gain = -diff.mean()
    fraction = gain/last[:,0].mean() if last[:,0].mean()>0 else 0.
    fixed = (primary['fixed'][:,0]-history[:,0]).mean()
    rough = (last[:,2]-history[:,2]).mean()
    ok=decisions(gain,fraction,hi,fixed,rough,alternate)
    print('History minus last paired 95% interval',f'{lo:+.9f}',f'{hi:+.9f}')
    print('Fractional improvement and neural roughness gain',f'{fraction:.9f}',f'{rough:+.9f}')
    print('Dense history criteria passed',ok)
    result=comp.paired(primary[CHEAP],history)
    checks.check_paired(primary[CHEAP]-history,result)
    passed=margins(result[2])
    print('128 minus 4096, continuous labels, full windy history')
    print('endpoint         difference      lower        upper        margin      pass')
    for label,d,l,h,b,p in zip(comp.LABELS,*result,comp.MARGINS,passed,strict=True):
        print(f'{label:12} {d:+.9f} {l:+.9f} {h:+.9f} {b:.9f}    {p}')
    print('All six margins passed',bool(passed.all()))
    return ok,passed,result


def evaluate(start, pre, post, sites, table, calm):
    print('Calm' if calm else 'Wind')
    blocks=pre.copy()
    if calm:
        blocks[:,:,6]=0.
    truth=np.broadcast_to(sites,(96,16))
    assert not any(np.isin(sites,grid).any() for grid in comp.GRIDS[1:])
    _,obs=comp.prefix(start,blocks,truth)
    assert obs.dtype==np.uint8 and obs.shape==(96,16,3,3)
    estimates=comp.fit(start,blocks,obs)
    if calm:
        assert np.all(obs==obs[:,:1])
        for k in (128,4096):
            for key in ('last','history'):
                assert np.all(estimates[f'{key} {k}']==.5-.5/k)
    estimates['known']=truth
    preds={k:comp.replay(start,blocks,post,v) for k,v in estimates.items()}
    for x in preds.values():
        x.setflags(write=False)
    exact=comp.replay(start,blocks,post,truth)
    np.testing.assert_array_equal(exact,preds['known'])
    stepped=replay.stepped_path(start,blocks,post,truth)
    a,b=(comp.measure(preds,z,table) for z in (exact,stepped))
    assert (a['known'][:,:2]==0.).all()
    assert audit.verify(start,blocks,post,truth,stepped,preds[HISTORY],b[HISTORY])==16
    for target,scores in ((exact,a),(stepped,b)):
        checks.verify_appearance(comp,table,preds[HISTORY],target,scores[HISTORY])
    print('Independent physical and material checks passed')
    print('Storm scores SHA256',record_hash([*a.values(),*b.values()]))
    d=replay.summarize(a,'Continuous',calm)
    e=replay.summarize(b,'Two seconds',calm)
    print('Stepped minus continuous MAE, thickness and signed order contrast')
    for k in a:
        print(f'{k:15}',*(f'{x:+.9f}' for x in (b[k][:,:2]-a[k][:,:2]).mean(0)))
    x,y=map(base.packed,(exact,stepped))
    print('Changed reference cover, frost, active support out of',x[...,0].size,
          np.sum(x[...,0]!=y[...,0]),np.sum(x[...,2]!=y[...,2]),
          np.sum((x[...,0]>10)!=(y[...,0]>10)))
    if calm:
        assert d[0]==e[0]==0.
        return a,b,None
    return a,b,report_wind(a,e)


def single_pass(development):
    start,pre,post=generator.weather(development=development)
    sites=generator.sites(development=development)
    assert start.shape==(96,1,2) and pre.shape==(3,96,10)
    assert all(z.shape==(96,10) for z in post)
    arrays=(start,pre,*post,sites)
    for x in arrays:
        assert np.isfinite(x).all()
        x.setflags(write=False)
    digest=record_hash(arrays)
    if development:
        assert digest == '3d5b2294f83f3a2f2a1e117fb87cc8a34fb9721a257e42bee45df123cf9385be'
        assert not np.isin(sites,comp.SITES).any()
        assert not np.isin(sites,base.GRID).any()
        assert not np.isin(start[:,0,0],base.weather()[0][:,0,0]).any()
    print('Development' if development else 'Training fixture')
    print('96 storm clusters, 16 sites, two orders. Thickness in mm. Angles in degrees.')
    print('Inputs SHA256',digest)
    print('K, standalone steps, shared steps per site, bytes last / all, UV queries per material')
    for k in (128,4096):
        print(k,3*k+9,3*k//16+9,3*k,9*k,32)
    x,y=comp.trial.training()
    table=comp.trial.fit(x,y)
    comp.trial.verify(x,y,table,base.MODEL)
    output=[evaluate(start,pre,post,sites,table,calm) for calm in (True,False)]
    assert record_hash(arrays)==digest
    return output


def double_pass():
    reports=[]
    for _ in range(2):
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            single_pass(True)
        reports.append(buf.getvalue())
    if reports[0]!=reports[1]:
        raise RuntimeError('Development replay disagreement')
    print('Two serial reports and per-storm digests agree.')
    # Compare full precision digests within this environment. Publish rounded
    # values so tiny platform-dependent arithmetic changes remain auditable.
    for line in reports[0].splitlines():
        if not line.startswith('Storm scores SHA256'):
            print(line)
