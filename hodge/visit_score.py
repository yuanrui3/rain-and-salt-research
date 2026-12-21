"""Evaluate branch-local streams together only after both decode."""
from math import hypot, sqrt
import numpy as np
from visit_stream import MODES, encode, decode
from visit_audit import replay
from normal_pair import metrics

SCHEDULES = {'Early': (2,3,8,14), 'Late': (2,7,8,14)}
COMMON = (2,8,14)
EPS = 1e-12


def magnitude(x):
    assert x.shape==(221,3)
    return hypot(*x.flat)/sqrt(221)


def number(x):
    if not np.isfinite(x):
        raise ValueError('nonfinite score')
    return format(x,'.17g')


def stream(source,mode):
    payload,display = encode(iter(source),mode)
    ties = []
    independent = replay(payload,source,mode,terminal_report=ties)
    np.testing.assert_array_equal(display,decode(payload))
    np.testing.assert_allclose(display,independent,atol=2e-14,rtol=0)
    return len(payload),display,ties


def evaluate(material,maps):
    if set(maps)!={2,3,7,8,14}:
        raise ValueError('unexpected visit schedule')
    decoded = {}
    scores = {}
    for mode in MODES:
        for schedule,times in SCHEDULES.items():
            seq = np.stack([maps[t] for t in times])
            first,second = [stream(seq[:,branch],mode) for branch in (0,1)]
            sizes = first[0],second[0]
            outputs = np.stack((first[1],second[1]),axis=1)
            decoded[mode,schedule] = outputs
            yield f'bytes {material} {mode} {schedule} {sizes[0]} {sizes[1]}'
            for branch,(_,_,ties) in enumerate((first,second)):
                key = f'{material} {mode} {schedule} {branch}'
                failed = sum(a!=b for k,i,x,a,b in ties)
                yield f'terminal {key} {len(ties)} {failed}'
                for k,i,x,a,b in ties:
                    yield f'half {key} {k} {i} {x} {a} {b}'
            for t,original,value in zip(times,seq,outputs,strict=True):
                np.testing.assert_array_equal(maps[t],original)
                e,d,c,down = metrics(original,value)
                strength = magnitude(value[1]-value[0])
                scores[mode,schedule,t] = e,d,c,strength,down
                yield f'view {material} {mode} {schedule} {t} '+ ' '.join(
                    number(x) for x in (e,d,c,strength)) + f' {down}'
        for t in COMMON:
            early,late = [decoded[mode,name][times.index(t)] for name,times in SCHEDULES.items()]
            diff = early-late
            change = (early[1]-early[0])-(late[1]-late[0])
            values = magnitude(diff[0]),magnitude(diff[1]),magnitude(change)
            yield f'drift {material} {mode} {t} '+' '.join(number(x) for x in values)
    for name in SCHEDULES:
        np.testing.assert_array_equal(decoded['Commit',name][1],decoded['Preview',name][1])
    if material=='analytic':
        passed = True
        for mode in ('Commit','Preview','Independent'):
            a,b = [decoded[mode,k][2] for k in SCHEDULES]
            d = magnitude((a[1]-a[0])-(b[1]-b[0]))
            passed &= (d>EPS) == (mode=='Commit')
        valid = all(not values[-1] for (mode,s,t),values in scores.items()
                    if mode!='Clear' and t==8)
        yield 'primary '+('unresolved' if not valid else 'pass' if passed else 'fail')


def run():
    from trace import inputs
    tables = {m:{} for m in ('analytic','table','neural')}
    for t,m,values in inputs():
        if t in (2,3,7,8,14):
            assert t not in tables[m]
            tables[m][t] = values.copy()
    for mat, maps in tables.items():
        np.testing.assert_array_equal(maps[2][0],maps[2][1])
        assert np.all(maps[14]==[0.,0.,1.])
        for line in evaluate(mat,maps):
            print(line)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
