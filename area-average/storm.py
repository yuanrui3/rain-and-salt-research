"""Relight the frozen timing comparison under the StormLighting.md protocol."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

from signal_controls import illuminate
from storm_scores import close, direction, scores

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'penalties'))
import packing

audit = packing.audit
NAMES = ('main','both','scaled','coarse')
assert Path(audit.__file__).resolve()==ROOT/'penalties/trace.py'


def recovered():
    # Replay both existing checks before evaluating the new observables.
    stream = StringIO()
    with redirect_stdout(stream):
        packing.run()
    audit.compare_lines(stream.getvalue(),(ROOT/'penalties/packing.txt').read_text(),
                        'penalties/packing.txt')
    events = audit.record()
    audit.check(events,audit.fixture())
    _,_,entries,images = events
    ref = entries[0][2]
    packed = audit.SURFACE.packed(ref)
    gate = audit.SURFACE.smooth((packed[...,0]/255.-.04)/.90)
    truth = audit.study.material(packed[...,2],gate,'reference')
    assert truth.shape==(164,2,16,4)
    inputs = {}
    for (name,q,target,_),image in zip(entries,images[1:],strict=True):
        if name not in NAMES:
            continue
        np.testing.assert_array_equal(target,ref)
        shape = (164,4,16)
        mask = image[3].reshape(shape)
        np.testing.assert_array_equal(mask[:,:2],mask[:,2:])
        close(mask,np.broadcast_to(np.tile(gate,(1,2))[...,None],shape))
        byte,raw = packing.channels(q,image)
        repeated = np.tile(gate,(1,2))
        np.testing.assert_array_equal(byte,audit.study.material(
            audit.SURFACE.packed(q)[...,2],repeated,'neural'))
        t = np.clip(-q[...,0]/1.6,0,1)
        continuous = .85*q[...,1]*(t*t*(3-2*t))
        close(raw,audit.SURFACE.material(continuous,repeated,'neural'),1e-12)
        inputs[name] = (byte,raw)
    assert set(inputs)==set(NAMES)
    return truth,inputs


def fmt(*xs):
    return ' '.join(f'{x:.13e}' for x in xs)


def changes(a,b):
    gap = a[0]-b[0]
    other = a[1]-b[1]
    close(gap,other,1e-12)
    labels = tuple(map(direction,gap))
    assert labels==tuple(map(direction,other))
    return labels


def run():
    truth,inputs = recovered()
    target,counts = illuminate(truth)
    print('clip target packed',*counts)
    blank,_ = scores(np.tile(target,(1,2,1,1)),target)
    assert all(not x.any() for row in blank.values() for x in row)
    print('score precision sample method view probe drift error mean_error')
    print('change precision sample comparator view group drift error mean_error')
    print('terms precision sample group mean_error_MS timing_MS pooled_MS variance_MS')
    for i,precision in enumerate(('packed','continuous')):
        lights = {}
        for name in NAMES:
            lights[name],counts = illuminate(inputs[name][i])
            print('clip',name,precision,*counts)
        for subset in ('all','without30'):
            keep = np.arange(164)!=(-1 if subset=='all' else 30)
            assert sum(keep)==(164 if subset=='all' else 163)
            table = {}
            for name in NAMES:
                table[name] = scores(lights[name][keep],target[keep])
                for (view,probe),(row,_) in table[name][0].items():
                    print('score',precision,subset,name,view,probe,fmt(*row))
            high,low = table['both'],table['main']
            for group in ('plane','outside'):
                for view in ('resolved','pooled'):
                    key = view,group
                    for other in ('main','scaled','coarse'):
                        flags = changes(high[0][key],table[other][0][key])
                        print('change',precision,subset,other,view,group,*flags)
                def delta(view):
                    key = view,group
                    return high[0][key][0]**2-low[0][key][0]**2
                d,e,m = delta('resolved')
                p = delta('pooled')[0]
                var = high[1][group]-low[1][group]
                close(m+d/4,e)
                close(p+var,d)
                print('terms',precision,subset,group,fmt(m,d/4,p,var))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
