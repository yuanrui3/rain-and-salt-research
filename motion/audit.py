"""Scalar replay with no camera matrices or vectorized visibility code."""
from itertools import product
from math import radians, degrees, sin, cos, atan2, hypot, fsum
from pathlib import Path

MODES = ('Attached','Smooth','Sliding','Frozen')


def mean(seq):
    return fsum(seq)/len(seq)


def polar(lon,lat,phase,smooth=False):
    a = 0. if smooth else .12*sin(5*phase+lat)
    c = 0. if smooth else .08*cos(3*phase-2*lat)
    # Horizontal radius before normalization, vertical height and heading.
    along = cos(lat)-c*sin(lat)
    up = sin(lat)+c*cos(lat)
    return lon+atan2(a,along),atan2(up,hypot(along,a))


def distance(a,b):
    # Haversine angle.
    t = sin((a[1]-b[1])/2)**2+cos(a[1])*cos(b[1])*sin((a[0]-b[0])/2)**2
    return degrees(2*atan2(t**.5,(1-t)**.5))


def light(d,k):
    return max(0.,cos(d[1])*cos(d[0]-k))


def replay():
    labels = (Path(__file__).with_name('results.txt')).read_text().splitlines()
    expected = {row[0]:row[1:] for row in map(str.split,labels)}
    totals = [0]*4
    per_pair = []
    scores = {mode:[] for mode in MODES}
    for k in range(20):
        start,stop = radians(18*k),radians(18*(k+1))
        group = {mode:[] for mode in MODES}
        for j,h in product(range(72),(-20,0,20)):
            u,b = radians(2.5+5*j),radians(h)
            on = [cos(u+t)*cos(b)>=.6 for t in (start,stop)]
            totals[[(True,True),(False,True),(True,False),(False,False)].index(tuple(on))] += 1
            if not all(on):
                continue
            true = polar(u,b,u)
            for mode in MODES:
                normals = [polar(u+t,b,u+t if mode=='Sliding' else u,mode=='Smooth')
                           for t in (start,stop)]
                if mode=='Frozen':
                    normals[1] = normals[0]
                local = [(d-t,v) for (d,v),t in zip(normals,(start,stop),strict=True)]
                lamps = [0.,radians(25),radians(-25)]
                change = [light(normals[1],l)-light(normals[0],l) for l in lamps]
                if mode=='Attached':
                    truth = change
                group[mode].append([distance(*normals),distance(*local),mean([distance(true,x) for x in local]),
                                    *map(abs,change),*[abs(v-w) for v,w in zip(change,truth,strict=True)]])
        per_pair.append(len(group['Attached']))
        for mode in MODES:
            scores[mode].append(list(map(mean,zip(*group[mode],strict=True))))
    assert expected['retained'][:3]==['entering','exiting','absent']
    assert totals==list(map(int,expected['retained'][3:]))
    assert per_pair==list(map(int,expected['retained_per_pair']))
    for mode in MODES:
        observed = list(map(mean,zip(*scores[mode],strict=True)))
        for i,(a,b) in enumerate(zip(observed,map(float,expected[mode]),strict=True)):
            assert abs(a-b)<=(1e-9 if i<3 else 1e-10)
    print('PASS polar replay of 36 metrics and independent membership counts')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    replay()
