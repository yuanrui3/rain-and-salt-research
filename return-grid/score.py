"""Compatibility and reconstruction errors conditional on frozen coarse fits."""
from fractions import Fraction as F

from centre import required, greatest
from predict import HERE, cases, expand, fit_archive, format_table, measure


def separation(left,right):
    return max(F(0),left[0]-right[1],right[0]-left[1])


def assess(anchors,observed,convex,prediction):
    d,r,_,limits,path = prediction
    assert set(limits) == set(observed) and not (set(anchors) & set(observed))
    fixed, query = expand(anchors,d), expand(observed,d)
    local = {}
    for t,band in query.items():
        single = separation(limits[t],band)
        assert single == required({**fixed,t:band},{t},convex)[0]
        local[t] = single, separation((path[t],path[t]),band)
    p = max(x for x,_ in local.values())
    e = max(y for _,y in local.values())
    j,w = required({**fixed,**query},query,convex)
    greatest({**fixed,**expand(query,j)},convex)
    assert 0 <= p <= j <= e <= j+r
    return p,j,e,w,local


def report(records, locked, prior):
    records = list(records)
    if format_table(records) != locked:
        raise ValueError('saved interpolation changed')
    data = dict(records)
    print('plot precision shape P_L J_L E_L J-P E-J witness passes:pointwise:fixed')
    for key,anchors,prediction in cases(records):
        plot,precision,shape = key
        convex = shape=='convex'
        d,r,ok,limits,path = prediction
        assert d == prior[(*key,'ten')]
        observed = {t:measure.interval(data[plot][t],precision=='rounded') for t in limits}
        p,j,e,w,local = assess(anchors,observed,convex,prediction)
        assert d+j >= prior[(*key,'all')]
        print(*key,p,j,e,j-p,e-j,','.join(map(str,w)) or '-',
              *(f'{t}:{x}:{y}' for t,(x,y) in local.items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(measure.read(),(HERE/'predictions.txt').read_text(),fit_archive())
