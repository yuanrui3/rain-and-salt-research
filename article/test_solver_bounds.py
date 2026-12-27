"""Retrospective bounds from printed aggregate losses. No refit or simulation."""
from pathlib import Path
from fractions import Fraction as F
from itertools import product
from math import isqrt

root = Path(__file__).resolve().parents[1]
fits = 'endpoint history schedule main both scaled'.split()
times = ('early', 'late')
fields = 'heat rime ice ice_order rough rough_order normal normal_order order_2s near'.split()
half = F(1, 2*10**11)


def read(text):
    rows = [s.split()[1:] for s in text.splitlines() if s.startswith('errors ')]
    assert rows[0] == ['method', 'time', *fields]
    scores = {}
    for arm, time, *cells in rows[1:]:
        assert (arm, time) not in scores
        assert all(len(x.split('.')[1]) == 11 for x in cells)
        scores[arm, time] = dict(zip(fields, map(F, cells), strict=True))
    assert set(scores) == set(product(fits+['coarse','step60','limit'], (*times,'average')))
    return scores


def bounds(scores, key):
    def values(arm):
        a, b = (scores[arm, t][key] for t in times)
        assert min(a,b) > half
        assert abs((a+b)/2 - scores[arm,'average'][key]) <= 2*half
        return a,b

    c = values('coarse')
    for arm in ('step60','limit'):
        assert max(values(arm))+half < min(c)-half
    fixed = min(min(values(m)) for m in fits)-half
    worst = max(c)+half
    assert fixed > worst
    if key in ('heat','rime','near'):
        A = min(sum(values(m)) for m in fits)-2*half
        B = sum(c)+2*half
        assert 43*A > 57*B


def verify_identity():
    # Four integer residuals in wet-early, dry-early, wet-late, dry-late order.
    # Use every combination, including zeros, sign changes and equalities.
    equality = [False, False]
    for a,b,c,d in product(range(-2,3),repeat=4):
        s = F(c+d-a-b,4)
        i = F(c-d-a+b,4)
        assert F((c-a)**2+(d-b)**2,2) == 4*(s*s+i*i)
        assert ((c-d)-(a-b))**2 == 16*i*i
        endpoint = (F(abs(a)+abs(b),2),F(abs(c)+abs(d),2),s*s+i*i)
        contrast = (abs(a-b),abs(c-d),4*i*i)
        for j,(early,late,radius2) in enumerate((endpoint,contrast)):
            assert (early-late)**2 <= 4*radius2
            if radius2 and (early-late)**2 == 4*radius2:
                equality[j] = True
    assert all(equality)


def upper_sqrt(square):
    scale = 10**14
    return F(isqrt(int(square*scale**2))+1,scale)


def drift_check(text, scores, article, note):
    modes = {}
    for line in text.splitlines():
        if not line.startswith('modes ') or line.startswith('modes method '):
            continue
        _, arm, channel, b, h, s, i, d = line.split()
        assert (arm,channel) not in modes
        s,i,d = map(F, (s,i,d))
        assert min(s,i,d) >= 0 and abs(d-4*i) <= 5*half
        modes[arm,channel] = s,i,d

    # Work in squared distances to test the endpoint bound exactly.
    for key, name, upper, lower in (
        ('ice','Endpoint thickness, ten-second reference','0.000386','0.001982'),
        ('ice_order','Thickness contrast, ten-second reference','0.000526','0.000795'),
        ('order_2s','Thickness contrast, two-second reference','0.000528','0.000797')):
        assert f'| {name} | {upper} | {lower} |' in note
        if key == 'ice_order':
            assert upper+' mm' in article and lower+' mm' in article
        tight = set()
        for arm in ['coarse', *fits]:
            s,i,d = modes[arm,'ice']
            radius2 = ((s+half)**2+(i+half)**2 if key=='ice' else ((d+half)/2)**2)
            m = scores[arm,'average'][key]
            gap = (F(upper)-m if arm=='coarse' else m-F(lower))-half
            assert gap > 0 and gap**2 >= radius2
            if max(0,gap-F(1,10**6))**2 < radius2:
                tight.add(arm=='coarse')
        assert tight == {False,True}
    for channel in ('normal','rough'):
        for key in (channel,channel+'_order'):
            def drift(arm):
                s,i,d = modes[arm,channel]
                if key == channel:
                    return 2*upper_sqrt((s+half)**2+(i+half)**2)
                return d+half
            for arm in fits:
                gap = scores[arm,'average'][key]-scores['coarse','average'][key]
                assert gap-2*half > F(7,100)*(drift(arm)+drift('coarse'))
                if key.endswith('_order'):
                    assert abs(gap)+2*half < (modes[arm,channel][2]-half)/2
                if key == 'normal_order' and arm == 'schedule':
                    assert gap == F('0.00000792926')
                    assert F(7,100)*drift(arm) < F('0.00000731')
    assert 'counts coarse 0 0 0 0 0 0' in text


def check(text, article, note):
    scores = read(text)
    for key in fields:
        bounds(scores,key)
    assert '43% and 57%' in note
    drift_check(text, scores, article, note)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify_identity()
    text = (root/'penalties/weather.txt').read_text()
    article = (root/'article/ShortPaper.md').read_text()
    note = (root/'article/Schedules.md').read_text()
    check(text, article, note)
    for altered in (text.replace('errors history late ', 'errors history early '),
                    text.replace('errors scaled late ', 'removed scaled late '),
                    text.replace('0.00035121974', '0.00351219740'),
                    text.replace('0.00045040341 0.00180161363','0.00065040341 0.00260161363')):
        try:
            check(altered, article, note)
        except AssertionError:
            continue
        raise AssertionError('Invalid archive accepted')
    print('PASS six fits, two schedules, ten error columns and bounded schedule selection')
