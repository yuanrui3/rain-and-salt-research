"""Account for continuous frost drift in the frozen four-cell comparison."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

from integral import gradients,signed
from test_terms import segment,coordinates

PRIOR = Path(__file__).resolve().parents[1]/'penalties'
sys.path.insert(0,str(PRIOR))
import study

ARMS = ('main','both')
KEEP = {'all':np.arange(164),'omit30':np.delete(np.arange(164),30),'only30':[30]}
METHODS = {'segment':segment,'axes':coordinates}
CUTOFF = 1.e-14


def prior_rms():
    result = {}
    for row in (PRIOR/'stages.txt').read_text(encoding='ascii').splitlines():
        tag,subset,name,*other = row.split()
        if tag=='rms' and name in ('continuous_input','continuous_gated'):
            key = subset,('open' if name=='continuous_input' else 'gated')
            assert key not in result
            result[key] = np.array(other[:2],float)
    assert set(result)=={(s,m) for s in ('all','omit30') for m in ('open','gated')}
    return result


def predictions():
    with redirect_stdout(StringIO()):
        design,folds,ref,_,_ = study.inputs()
        estimates = study.crossfit(design,folds,ref)
    assert folds.shape==(164,) and folds[30]==3
    module = study.SURFACE
    mask = module.smooth((module.packed(ref)[...,0]/255.-.04)/.90)
    assert mask.shape==(164,2)
    return estimates,mask


def fields(q,mask):
    assert q.shape==(164,4,2)
    states = np.stack([np.maximum(-q[...,0],0.)/1.6,q[...,1]],axis=2)
    assert np.all(states>=0) and np.all(states[...,1]<=1)
    data = {(g,m):[] for g in ('open','gated') for m in METHODS}
    for cells,weights in zip(states,mask):
        p1,p2,p3,p4 = cells.tolist()
        w,d = (p1,p3),(p2,p4)
        gradients(*w)
        gradients(*d)
        for label,gates in (('open',(1.,1.)),('gated',weights)):
            for name,method in METHODS.items():
                data[label,name].append(signed(w,d,gates,method))
    # Rebuild the original scalar directly with the earlier vector implementation.
    raw = .85*q[...,1]*study.SURFACE.smooth(study.SURFACE.mm(q)/1.6)
    for (label,name),records in data.items():
        signal = raw if label=='open' else raw*np.tile(mask,(1,2))
        expected = signal @ np.array([-1.,1.,1.,-1.])
        data[label,name] = np.asarray(records)
        np.testing.assert_allclose(data[label,name][:,2],expected,rtol=0,atol=1.e-12)
    return data


def energy(records):
    c,s,d = records.T
    out = np.array([c@c,s@s,2*(c@s),d@d])/len(c)
    assert abs(out[:3].sum()-out[3])<=CUTOFF
    return out


def sign(x):
    return '+' if x>CUTOFF else '-' if x<-CUTOFF else '0'


def measure():
    reference = prior_rms()
    estimates,mask = predictions()
    left,right = [fields(estimates[arm],mask) for arm in ARMS]
    report = ['mask path subset fit mean_C2 mean_S2 twice_mean_CS mean_D2']
    decisions = ['decision mask path subset C2 S2 twice_CS D2 S_terms_necessary']
    for gate,path in left:
        rows = {}
        for subset,indices in KEEP.items():
            a,b = [energy(table[gate,path][indices]) for table in (left,right)]
            if subset!='only30':
                np.testing.assert_allclose(np.sqrt([a[3],b[3]]),reference[subset,gate],rtol=0,atol=1.e-10)
            diff = b-a
            assert abs(diff[:3].sum()-diff[3])<=CUTOFF
            rows[subset] = np.stack([a,b,diff])
            for arm,terms in zip(('main','both','difference'),rows[subset]):
                report.append(' '.join((gate,path,subset,arm,*(f'{x:.12e}' for x in terms))))
            answer = 'no_increase' if diff[3]<=CUTOFF else ('yes' if diff[0]<=CUTOFF else 'no')
            decisions.append(' '.join(('decision',gate,path,subset,*map(sign,diff),answer)))
        recovered = (rows['omit30']*163+rows['only30'])/164
        np.testing.assert_allclose(recovered,rows['all'],rtol=0,atol=CUTOFF)
    return '\n'.join(report+decisions)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(measure(),end='')
