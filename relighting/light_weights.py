"""Exact sensitivity of paired relighting scores to pooling."""
from fractions import Fraction as F
from itertools import product
from statistics import mean

LIGHTS = ('signal','null')
SLOTS = ('ref','X','Y')
UNIT = 'linear'


def design(size=5):
    return tuple((s,p,i) for s,p,n in [('S',0,1),('S',1,size),('T',0,2)]
                 for i in range(n))


def losses(ref,pred):
    a,b = ref
    x,y = pred
    return abs((x-y)-(a-b)),F(abs(x-a)+abs(y-b),2)


def weights(keys):
    sources = {s for s,p,i in keys}
    pairs = {s:{p for t,p,i in keys if t==s} for s in sources}
    w = {}
    for k in keys:
        count = sum(r[:2]==k[:2] for r in keys)
        w[k] = F(1,len(sources)*len(pairs[k[0]])*count)
    assert sum(w.values())==1
    return w


def nested(values):
    groups = {}
    for (s,p,i),v in values.items():
        groups.setdefault(s,{}).setdefault(p,[]).append(v)
    return mean(mean(mean(sites) for sites in pairs.values()) for pairs in groups.values())


def make(keys):
    for k,light,slot in product(keys,LIGHTS,SLOTS):
        if light=='null':
            pair = (F(1,2),F(1,2))
        else:
            switch = (slot=='X' and k[:2]!=('S',1)) or (slot=='Y' and k[:2]==('S',1))
            pair = (0,1) if switch else (1,0)
        yield k,light,slot,UNIT,pair


def score(keys,rows):
    expected = set(product(keys,LIGHTS,SLOTS))
    obs = {}
    for key,light,slot,unit,pair in rows:
        label = key,light,slot
        if label not in expected or label in obs or unit!=UNIT:
            raise ValueError('invalid label, repeat or unit')
        if len(pair)!=2 or not all(type(v) in (int,F) and 0<=v<=1 for v in pair):
            raise ValueError('expected two rational linear intensities')
        obs[label] = pair
    if set(obs)!=expected:
        raise ValueError('missing eligible reading')
    w = weights(keys)
    out = {}
    for light,slot in product(LIGHTS,SLOTS[1:]):
        records = {k:losses(obs[k,light,'ref'],obs[k,light,slot]) for k in keys}
        metrics = []
        for channel in (0,1):
            parts = {k:F(v[channel]) for k,v in records.items()}
            typical = nested(parts)
            assert typical==sum(w[k]*v for k,v in parts.items())
            metrics.extend((typical,mean(parts.values())))
        out[light,slot] = tuple(metrics)
    for slot in SLOTS[1:]:
        out['average',slot] = tuple(map(mean,zip(*(out[l,slot] for l in LIGHTS))))
    return out


def check(keys,rows):
    table = score(keys,rows)
    assert table==score(keys,reversed(rows))
    assert table==score(keys,[(k,l,s,u,p[::-1]) for k,l,s,u,p in rows])
    bad = [rows[1:],rows+[rows[0]],[r for r in rows if r[1]=='signal'],
           [r for r in rows if r[:3]!=(keys[-1],'null','Y')]]
    k,l,s,u,p = rows[-1]
    for unit,value in [('encoded',p),(u,(float('nan'),1)),(u,(2,0))]:
        bad.append(rows[:-1]+[(k,l,s,unit,value)])
    for altered in bad:
        try:
            score(keys,altered)
        except ValueError:
            continue
        raise AssertionError('accepted altered inputs')
    return table


def extremes():
    errors = set()
    for a,b,x,y,z,t in product(range(2),repeat=6):
        one,two = losses((a,b),(x,y)),losses((a,b),(z,t))
        errors.add(tuple(i-j for i,j in zip(one,two)))
    assert {(2,1),(-2,-1)}<=errors
    assert all(abs(c)<=2 and abs(m)<=1 for c,m in errors)
    keys = design()
    w = weights(keys)
    peak = [0,0]
    for signs in product((-1,1),repeat=8):
        for channel,d in enumerate((2,1)):
            vals = {k:F(d*s) for k,s in zip(keys,signs)}
            peak[channel] = max(peak[channel],abs(nested(vals)-mean(vals.values())))
    tv = sum(abs(v-F(1,8)) for v in w.values())/2
    assert peak==[4*tv,2*tv]


def main():
    extremes()
    print('sites light method contrast_nested contrast_pool branch_nested branch_pool')
    for size in (5,10):
        keys = design(size)
        result = check(keys,list(make(keys)))
        tv = sum(abs(v-F(1,len(keys))) for v in weights(keys).values())/2
        for light in (*LIGHTS,'average'):
            for method in SLOTS[1:]:
                print(len(keys),light,method,*result[light,method])
            a,b = (result[light,method] for method in SLOTS[1:])
            if light=='null':
                assert not any(a+b)
            else:
                d = [x-y for x,y in zip(a,b)]
                scale = 1 if light=='signal' else F(1,2)
                assert d[0]>0>d[1] and d[2]>0>d[3]
                assert d[0]-d[1]==4*tv*scale and d[2]-d[3]==2*tv*scale
        print('total_variation',len(keys),tv)
        if size==5:
            before = result
        else:
            assert all(before[k][::2]==result[k][::2] for k in result)


if __name__=='__main__':
    main()
