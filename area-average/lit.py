"""Fixed-probe signed contact scores. See Lighting.md for the design."""
from pathlib import Path
import numpy as np

from average import report as material_report, study
from signal_controls import illuminate, response, integrated

HERE = Path(__file__).resolve().parent
MODES = ('neural','table','omitted')
GROUPS = {'plane':list(range(8)), 'outside':list(range(8,12))}
SETTINGS = {'point':(0,0),'reference':(0,5),'matched':(5,5),'prediction':(5,0)}


def decision(x):
    if not np.isfinite(x):
        raise ValueError('nonfinite score')
    return 'neural' if x < -1e-12 else 'table' if x > 1e-12 else 'tie'


def same(x,y):
    np.testing.assert_allclose(x,y,rtol=0,atol=1e-14)
    assert decision(x)==decision(y)


def record(*fields):
    return ' '.join(f'{x:.14e}' if isinstance(x,(float,np.floating)) else str(x)
                    for x in fields)


def signals(time,fields):
    counts,outputs = [],{}
    for name in (*MODES,'target'):
        image,stats = illuminate(fields[name])
        assert image.shape==(2,17,13,12)
        counts.append(record('clip',time,name,*stats))
        for width in (0,5):
            v = response(image,width)
            assert v.shape==(15,11,12)
            if name=='omitted' or time not in study.LIVE:
                assert not np.any(v)
            if name=='target':
                identity = integrated(image[1],width)-integrated(image[0],width)
                np.testing.assert_array_equal(v,identity)
            outputs[name,width] = v
    return counts,outputs


def scores(time,outputs):
    gaps = {}
    for label,(p,q) in SETTINGS.items():
        target = outputs['target',q]
        errors = [outputs[name,p]-target for name in MODES]
        a,b,_ = errors
        losses = np.stack([(x*x).mean(axis=(0,1)) for x in errors])
        manual = ((a-b)*(a+b)).mean(axis=(0,1))
        if time not in study.LIVE:
            assert not np.any(losses)
        for j in range(12):
            n,t,o = losses[:,j]
            gap = n-t
            same(gap,manual[j])
            yield record('lamp',time,label,j+1,n,t,o,gap,decision(gap))
        for group,ids in GROUPS.items():
            n,t,o = losses[:,ids].mean(axis=1)
            gap = n-t
            same(gap,manual[ids].mean())
            same(gap,((a[...,ids]-b[...,ids])*(a[...,ids]+b[...,ids])).mean())
            gaps[label,group] = gap
            removed = []
            for i in ids:
                kept = [j for j in ids if j!=i]
                reduced = losses[0,kept].mean()-losses[1,kept].mean()
                same(reduced,manual[kept].mean())
                removed.append(reduced)
            yield record('group',time,label,group,n,t,o,gap,decision(gap),
                         min(removed),max(removed))
    for group,ids in GROUPS.items():
        pieces = []
        for name in MODES[:2]:
            e = (outputs[name,0]-outputs['target',5])[...,ids]
            b = (outputs[name,5]-outputs[name,0])[...,ids]
            cross,square = (2*e*b).mean(), (b*b).mean()
            same(cross+square,((e+b)**2).mean()-(e**2).mean())
            pieces.append((cross,square))
        cross,square = np.subtract(*pieces)
        delta = gaps['matched',group]-gaps['reference',group]
        same(cross+square,delta)
        yield record('terms',time,group,cross,square,cross+square)


def run():
    assert list(material_report())==(HERE/'results.txt').read_text().splitlines()
    fit = study.compare.trial.fit(*study.compare.trial.training())
    print('clip time material negative_light zero_light negative_half zero_half')
    print('lamp_or_group time setting id neural table omitted gap winner [leave_min leave_max]')
    print('terms time group cross square total')
    for time in study.TIMES:
        counts,outputs = signals(time,study.originals(time,fit))
        for line in (*counts,*scores(time,outputs)):
            print(line)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
