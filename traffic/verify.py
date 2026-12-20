"""Independent constructive check in half-litres. No imports from the scorer."""
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent


def slope(a,b):
    return Q(b[1]-a[1],b[0]-a[0])


def envelope(t,hi,convex):
    if not convex:
        return [min(hi[:i+1]) for i in range(len(t))]
    hull = []
    for point in zip(t,hi):
        while len(hull)>1 and slope(hull[-2],hull[-1]) >= slope(hull[-1],point):
            hull.pop()
        hull.append(point)
        if point[1]==min(hi):
            break
    y = []
    for x in t:
        for a,b in zip(hull,hull[1:]):
            if x<=b[0]:
                y.append(a[1]+(x-a[0])*slope(a,b))
                break
        else:
            y.append(hull[-1][1])
    return y


def certificate(t,lo,hi,convex):
    # Translate the entire upper envelope upward by the same fitted width.
    cap = envelope(t,hi,convex)
    shift = Q(max([0]+[a-b for a,b in zip(lo,cap)]),2)
    fit = [v+shift for v in cap]
    assert all(a-shift<=v<=b+shift for a,b,v in zip(lo,hi,fit))
    rate = [slope(a,b) for a,b in zip(zip(t,fit),zip(t[1:],fit[1:]))]
    assert all(s<=0 for s in rate)
    if convex:
        assert rate==sorted(rate)
    return shift,fit


def parse(token,rounded):
    units,fraction = token.split('.')
    assert len(fraction) in (2,3)
    value = 2*int(units+fraction.ljust(3,'0'))
    radius = (1 if len(fraction)==3 else 10) if rounded else 0
    return value-radius,value+radius


def verify_witness(passes,low,high,delta,w,convex):
    if not delta:
        assert w=='-'
        return
    points = list(map(int,w.split(',')))
    assert points==sorted(set(points))
    ids = [passes.index(x) for x in points]
    j,i = ids[:2]
    if len(ids)==2:
        assert high[j]+delta==low[i]-delta
    else:
        assert convex and len(ids)==3
        k = ids[2]
        a = (passes[j],high[j]+delta)
        b = (passes[i],low[i]-delta)
        c = (passes[k],high[k]+delta)
        assert slope(a,b)==slope(b,c)


def main():
    source = (HERE/'volumes.csv').read_text().splitlines()
    ticks = list(map(int,source[0].split(',')[1:]))
    tables = {}
    for row in source[1:]:
        name,*data = row.split(',')
        tables[name] = {t:v for t,v in zip(ticks,data) if v!='-'}
    assert list(map(len,tables.values()))==[9,10,10] and 35 not in tables['HSM']
    lines = (HERE/'results.txt').read_text().splitlines()[1:]
    scores,hidden = {},{}
    for line in lines:
        if line.startswith('hidden '):
            _,name,mode,shape,value = line.split()
            hidden[name,mode,shape] = Q(value)
            continue
        name,mode,grid,shape,n,d,w = line.split()
        assert mode in ('rounded','printed') and shape in ('monotone','convex')
        series = tables[name]
        t = {'all':sorted(series),'odd':[x for x in (1,5,15,25,35) if x in series],
             'ten':list(range(0,41,10))}[grid]
        assert len(t)==int(n)
        lo,hi = zip(*(parse(series[x],mode=='rounded') for x in t))
        delta,_ = certificate(t,lo,hi,shape=='convex')
        assert delta==2*Q(d)
        verify_witness(t,lo,hi,delta,w,shape=='convex')
        scores[name,mode,grid,shape] = delta/2
    assert len(lines)==48 and len(scores)==36 and len(hidden)==12
    for (name,mode,shape),value in hidden.items():
        assert scores[name,mode,'all',shape]-scores[name,mode,'ten',shape]==value>=0
    print('PASS 36 feasible curves with optimality checks and 12 differences')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
