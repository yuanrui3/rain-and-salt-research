"""Generated records only. Intervene on inputs before each prediction."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np
import boundary as b
from lighting_boundary import same,delta,endpoints
from test_lighting_boundary import check

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sensitivity'))
import transfer as t

EPS=1e-10
ARMS=('WeatherFlag','Combined')


def predict(weather,arrival,labels):
    with TemporaryDirectory() as td:
        _,result=b.observe(Path(td),weather,arrival,labels)
    return {k:result[k] for k in ARMS}


def lighting(z,ids,kind,table):
    assert z.shape==(128,2,2) and np.isfinite(z).all()
    if kind=='lookup':
        m=t.base.trial.table_surface(z,ids,table)
    else:
        m=t.base.trial.pairs.surface(z,ids,kind,None)
    image=t.shade(m)[0]
    out=t.checked_contrast(image)
    endpoints(image,out)
    return out


def run():
    check()
    weather,arrival,labels=b.fixture()
    table=t.base.trial.fit(*t.base.trial.training())
    original=predict(weather,arrival,labels)
    print('fold change arm material frost prediction target absolute_error')
    for fold in range(4):
        held=b.FOLD==fold
        ids=np.flatnonzero(held)
        assert len(ids)==128 and np.array_equal(t.study.IDS[held],ids)
        zero=labels.copy()
        zero[held]=0
        empty=arrival.copy()
        empty[held]=0
        masked=predict(weather,arrival,zero)
        blind=predict(weather,empty,labels)
        y=labels[held]
        target=lighting(y,ids,'reference',table)
        for change,other,y2 in [('labels',masked,zero[held]),('arrival',blind,y)]:
            target2=lighting(y2,ids,'reference',table)
            dt=delta(target,target2)
            if change=='arrival':
                same(target,target2)
            else:
                assert dt>EPS
            for arm in ARMS:
                z,z2=original[arm][held],other[arm][held]
                fixed=change=='labels' or arm=='WeatherFlag'
                if fixed:
                    same(z,z2)
                else:
                    assert delta(z,z2)>EPS
                for kind in ('neural','lookup'):
                    v=lighting(z,ids,kind,table)
                    w=lighting(z2,ids,kind,table)
                    de=delta(abs(v-target),abs(w-target2))
                    if fixed:
                        same(v,w)
                    else:
                        assert delta(v,w)>EPS
                    if change=='labels':
                        assert de>EPS
                    elif fixed:
                        same(abs(v-target),abs(w-target2))
                    print(fold,change,arm,kind,*(f'{d:.10f}' for d in (delta(z,z2),delta(v,w),dt,de)))
        for kind in ('neural','lookup'):
            v=lighting(y,ids,kind,table)
            w=lighting(zero[held],ids,kind,table)
            observed=delta(v,w)
            assert observed>EPS
            print('control',fold,kind,f'{observed:.10f}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
