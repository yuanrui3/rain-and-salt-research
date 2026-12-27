"""Measure contrast accuracy and timing drift on the same keyed storm predictions."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'coverage'))
import measure
import pair_score
from independent import verify
from pair_metrics import transitions
from response_error import paired_error
from joint_accuracy import classify, LABELS
from storm_interval import sign


def replay():
    z,w = measure.replay.fixture()
    keys = tuple((i,z[2*i:2*i+2].tobytes(),w[2*i:2*i+2].tobytes()) for i in range(164))
    assert len(set(keys))==164
    capture = measure.measure()
    verify(capture,measure.report(capture))
    ref,rc,target,cases = capture
    assert np.array_equal(ref[:,:2],ref[:,2:])
    assert np.array_equal(target[:,:2],target[:,2:])
    records = (Path(measure.__file__).parent/'results.txt').read_text().splitlines()
    expected = {tuple(r[1:5]):float(r[6]) for r in map(str.split,records) if r[0]=='score'}
    assert len(expected)==24
    groups = {}
    for mode,source in product(measure.MODES,measure.SOURCES):
        arms,errors = {},{}
        for model in ('main','both'):
            q,_,_,rendered = cases[model]
            field,_ = rendered[mode,source]
            arms[model] = q,(ref[:,:2],),(field,)
            for channel,col in measure.FIELDS.items():
                a,b = paired_error(field[...,col],target[...,col])
                assert abs(a.mean()-expected[model,mode,channel,source])<=1e-9
                errors[model,channel] = a,b
        physical = classify(keys,arms,0,0)
        assert tuple(physical)==keys
        changes = []
        for channel in ('rough','normal'):
            x,y = errors['both',channel]
            u,v = errors['main',channel]
            delta = sign(x-u)
            assert np.array_equal(delta,sign(y-v))
            changes.append([LABELS[j+1] for j in delta])
        groups[mode,source] = {key:physical[key]+r+n
                               for key,r,n in zip(keys,*changes,strict=True)}
    gate = measure.mask(rc[:,:2])
    counts = dict(zip(keys,(gate>0).sum(axis=1),strict=True))
    assert Counter(counts.values())=={2:84,1:17,0:63}
    return groups,counts


def reconcile(groups):
    primary = groups['neural','reference']
    keys = tuple(primary)
    assert all(tuple(g)==keys for g in groups.values())
    assert all(v[:2]==primary[k][:2] for g in groups.values() for k,v in g.items())
    old = (HERE/'joint_accuracy.txt').read_text().splitlines()[1:82]
    hist = Counter(v[:4] for v in primary.values())
    assert len(old)==81 and sum(hist.values())==164
    for row in old:
        cells=row.split()
        assert hist[''.join(cells[:4])]==int(cells[4])
    tables = {}
    for mode in measure.MODES:
        for j,channel in enumerate(('rough','normal'),2):
            rows = [np.array([LABELS.index(g[k][j])-1 for k in keys])
                    for g in (groups[mode,'reference'],groups[mode,'predicted'])]
            tables[mode,channel] = transitions(*rows)
    output = StringIO()
    with redirect_stdout(output):
        pair_score.report(tables)
    assert output.getvalue()==(Path(measure.__file__).parent/'PairResults.md').read_text()


def report(groups,counts):
    reconcile(groups)
    primary = groups['neural','reference']
    keep = {key for key,value in primary.items() if value[:4]=='LLHH'}
    assert len(keep)==9 and counts.keys()==primary.keys()
    yield 'reference_coverage both one neither'
    yield 'original_nine '+' '.join(str(sum(counts[k]==n for k in keep)) for n in (2,1,0))
    yield 'material coverage LL LT LH TL TT TH HL HT HH retained_drift retained_six new_six all_six'
    for (mode,source),g in groups.items():
        table = Counter(g[k][4:] for k in keep)
        drift = {k for k in keep if g[k][2:4]=='HH'}
        all_six = {k for k,row in g.items() if row=='LLHHHH'}
        assert all_six&keep=={k for k in drift if g[k][4:]=='HH'}
        values = [table[a+b] for a,b in product(LABELS,repeat=2)]
        assert sum(values)==9
        yield ' '.join([mode,source,*map(str,values),str(len(drift)),str(len(all_six&keep)),
                        str(len(all_six-keep)),str(len(all_six))])


if __name__=='__main__':
    print(*report(*replay()),sep=chr(10))
