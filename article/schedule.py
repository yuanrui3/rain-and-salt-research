"""Schedule-weight sensitivity using only released per-schedule error rows."""
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent/'penalties'/'weather.txt'
RESP = ('ice_order','order_2s','rough_order','normal_order')
CONTROLS = ('main','scaled','coarse')
TIMES = ('early','late')
UNIT = 10**11
TOL = 100   # 1e-9 in units of the final printed digit


def tick(v):
    assert len(v.split('.')[1]) == 11
    n = F(v)*UNIT
    assert n.denominator == 1
    return int(n)


def archive():
    raw = [row.split() for row in ARCHIVE.read_text().splitlines()]
    def get(*fields):
        key = list(fields)
        value, = [r[len(key):] for r in raw if r[:len(key)] == key]
        return value
    names = get('errors','method','time')
    e, d, count = {}, {}, {}
    for m in ('both', *CONTROLS):
        for t in (*TIMES, 'average'):
            line = get('errors', m, t)
            for k, val in zip(names,line,strict=True):
                e[m,t,k] = tick(val)
        for k in names:
            assert abs(e[m,'early',k]+e[m,'late',k]-2*e[m,'average',k]) <= 2
        for k in ('ice','rough','normal'):
            d[m,k] = tick(get('modes',m,k)[-1])
        count[m] = list(map(int,get('counts',m)[:4]))
    return e,d,count,get


def margins(e, m):
    return {k: tuple(e['both',t,k]-e[m,t,k] for t in TIMES) for k in RESP}


def interval(lines, shift=0):
    # Strict half-lines intersected with [0,1]. The booleans mean closed ends.
    lo, hi, left, right = F(0), F(1), True, True
    for a,b in lines:
        if a == b:
            if b+shift >= -TOL:
                return None
            continue
        cross = F(-TOL-shift-b,a-b)
        if a < b and cross >= lo:
            lo,left = cross,False
        if a > b and cross <= hi:
            hi,right = cross,False
    if lo >= hi:
        return None
    return lo,hi,left,right


def show(interval):
    if interval is None:
        return 'empty'
    a,b,l,r = interval
    return ('[' if l else '(')+str(a)+','+str(b)+(']' if r else ')')


def other_checks(m, e, d, count):
    failed = []
    for k in ('ice','rough','normal'):
        delta = d['both',k]-d[m,k]
        if (delta >= -TOL if k == 'ice' else delta > TOL):
            failed.append(k+'_drift')
    for i,t in enumerate(TIMES):
        for k in ('heat','rime','ice','rough','normal'):
            if e['both',t,k]-e[m,t,k] > TOL:
                failed.append(t+'_'+k)
        for j,k in enumerate(('false','missed')):
            at = 2*i+j
            if count['both'][at] > count[m][at]:
                failed.append(t+'_'+k)
    return failed


def main():
    e,d,count,get = archive()
    print('control channel early_ticks late_ticks nominal guaranteed possible')
    pooled = []
    def emit(m, k, lines):
        a,b = lines[0] if len(lines) == 1 else ('-', '-')
        print(m, k, a, b, *(show(interval(lines,s)) for s in (0,1,-1)))
    for m in CONTROLS:
        delta = margins(e,m)
        for k, pair in delta.items():
            emit(m,k,[pair])
        lines = list(delta.values())
        emit(m,'joint',lines)
        if m != 'coarse':
            pooled.extend(lines)
        independent = other_checks(m,e,d,count)
        original = [k for k,(a,b) in delta.items() if a+b >= -2*TOL]
        assert set(independent+original) == set(get('failed_against',m))
        print('fixed_failures',m,len(independent),*independent)
        for p in (F(0), F(1,2), F(1)):
            fails = [k for k,(a,b) in delta.items() if p*a+(1-p)*b >= -TOL]
            print('response_failures',m,p,len(fails),*fails)
    emit('main+scaled','joint',pooled)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
