"""Verify completeness, signs and summaries from decimal table entries alone."""
from decimal import Decimal as D
from itertools import product

MODES = ('byte','raw')
CLOCKS = ('fixed','FF','RR','FR','RF','average')
MEASURES = ('drift','error','copy_drift')
BASELINES = ('main','scaled','coarse')
LIMIT = D('1e-12')


def direction(x):
    return 'lower' if x< -LIMIT else 'higher' if x>LIMIT else 'tie'


def validate(lines):
    rows = [line.split() for line in lines]
    assert len(rows)==158
    assert rows[0]=='precision arm clock drift error copy_drift'.split()
    assert rows[49]=='precision control clock metric both_minus_control direction reversal'.split()
    scores = {}
    for precision,arm,clock,*parts in rows[1:49]:
        key = precision,arm,clock
        assert key not in scores and len(parts)==3
        values = list(map(D,parts))
        assert all(v.is_finite() and v>=0 for v in values)
        scores[key] = dict(zip(MEASURES,values,strict=True))
    assert set(scores)==set(product(MODES,(*BASELINES,'both'),CLOCKS))
    for precision,arm in product(MODES,(*BASELINES,'both')):
        s = {clock:scores[precision,arm,clock] for clock in CLOCKS}
        for clock in ('fixed','FF','RR','average'):
            assert s[clock]['copy_drift']<=LIMIT
        assert abs(s['FR']['copy_drift']-s['RF']['copy_drift'])<=LIMIT
        # A norm of the mean cannot exceed the mean of the norms.
        for metric in MEASURES:
            for a,b in (('FF','RR'),('FR','RF')):
                assert 2*s['average'][metric]<=s[a][metric]+s[b][metric]+LIMIT
    records = {}
    for mode,control,clock,metric,delta,sign,flip in rows[50:]:
        key = mode,control,clock,metric
        assert key not in records and flip in ('yes','no')
        high = scores[mode,'both',clock][metric]
        low = scores[mode,control,clock][metric]
        v = D(delta)
        assert v.is_finite() and direction(v)==sign
        assert abs(v-(high-low))<=D('2e-15')*max(high,low,abs(v))
        records[key] = sign,flip
    assert set(records)==set(product(MODES,BASELINES,CLOCKS,MEASURES))
    for (mode,control,clock,metric),(sign,flip) in records.items():
        fixed = records[mode,control,'fixed',metric][0]
        assert (flip=='yes')==({sign,fixed}=={'higher','lower'})
    return records
