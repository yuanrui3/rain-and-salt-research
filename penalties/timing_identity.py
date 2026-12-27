"""Check whether requiring one common timing mixture changes membership."""
from itertools import product
from unittest.mock import patch
import timing_mix as m
from timing_decimal import independent

CONFIGS = tuple(product(('neural','analytic'),('reference','predicted')))
LABELS = ('every_all','interior_all','interior_any','some_common','some_separate','some_any')


def align(keys, tables):
    if (not keys or len(set(k[1:] for k in keys))!=len(keys)
            or tuple(k[0] for k in keys)!=tuple(range(len(keys)))):
        raise ValueError('unexpected or duplicate input')
    if tuple(tables)!=CONFIGS:
        raise ValueError('configuration mismatch')
    for table in tables.values():
        if tuple(k for k,v in table)!=keys:
            raise ValueError('missing, reordered or repeated pair')
    return zip(*(tuple(v for k,v in rows) for rows in tables.values()),strict=True)


def combine(cells):
    if len(cells)!=4 or any(len(rows)!=3 for rows,d in cells):
        raise ValueError('need three channels for each configuration')
    separate = [m.eligibility(rows,d) for rows,d in cells]
    rows = [line for block,d in cells for line in block]
    drift = all(d for block,d in cells)
    common = m.eligibility(rows,drift)
    assert common==m.oracle(rows,drift)
    assert common[3]==all(v[3] for v in separate)
    assert not common[4] or all(v[4] for v in separate)
    return (common[3],all(v[5] for v in separate),any(v[5] for v in separate),
            common[4],all(v[4] for v in separate),any(v[4] for v in separate))


def decisions():
    z,w = m.prior.measure.replay.fixture()
    keys = tuple((i,z[2*i:2*i+2].tobytes(),w[2*i:2*i+2].tobytes()) for i in range(164))
    records = []
    tables = {}
    # Record the arguments to the unmodified timing test, once per storm and
    # configuration. Get row keys from its checked replay on the same invocation.
    check = m.eligibility
    replay = m.prior.replay
    def observe(rows,drift):
        records.append((tuple(rows),drift))
        return check(rows,drift)
    def read():
        groups,counts = replay()
        assert tuple(groups)==CONFIGS
        for key,g in groups.items():
            tables[key] = tuple(g)
        return groups,counts
    capture = m.prior.measure.measure()
    with patch.object(m.prior.measure,'measure',return_value=capture):
        with patch.object(m,'eligibility',observe), patch.object(m.prior,'replay',read):
            lines = list(m.report())
    assert len(records)==4*164 and len(lines)==13
    for i,c in enumerate(CONFIGS):
        cells = records[i*164:(i+1)*164]
        totals = [sum(v) for v in zip(*(check(*x) for x in cells),strict=True)]
        assert lines[1+3*i].split()[:8]==[*c,*map(str,totals)]
        tables[c] = tuple(zip(tables[c],cells,strict=True))
    result = tuple(map(combine,align(keys,tables)))
    assert result==tuple(independent(capture))
    return result


def report():
    data = decisions()
    assert len(data)==164
    for name,col in zip(LABELS,zip(*data,strict=True),strict=True):
        print(name,sum(col))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
