"""Retrospective ordering for two fixed predictors under quadratic material laws."""
from fractions import Fraction as F
from math import sqrt
from pathlib import Path

from ranking import LO, MONO, realize
from ranking_check import exact_rows, direct, comparison

HERE = Path(__file__).resolve().parent
DOMAINS = (('monotone',MONO),('full',LO))


def stages():
    archive = (HERE.parent/'penalties'/'stages.txt').read_text().splitlines()
    return {(v[1],v[2]):tuple(map(float,v[3:5])) for v in (line.split() for line in archive)
            if v[0]=='rms' and v[1] in ('all','omit30')}


def rows(inputs,path,channel,omit):
    both = []
    for key in ('main','both'):
        data = inputs[key][path]
        assert data[channel].shape==data[2].shape==(164,4)
        pairs = exact_rows((f,m) for i,(f,m) in enumerate(zip(data[channel],data[2],strict=True))
                           if not (i==30 and omit))
        assert len(pairs)==164-int(omit)
        both.append(pairs)
    return both


def verify_old(pairs,stored,subset,tag):
    for label,c in [('base',F(42,100)),('gated',F(1))]:
        for arm,published in zip(pairs,stored[subset,tag+'_'+label],strict=True):
            assert abs(sqrt(direct(arm,c,c))-published)<=1e-10


def measure(inputs,stored):
    for subset in ('all','omit30'):
        for i,tag in enumerate(('continuous','byte')):
            primary,other = (rows(inputs,p,i,subset=='omit30') for p in (0,1))
            for pair in (primary,other):
                verify_old(pair,stored,subset,tag)
            poly,results = comparison(*primary)
            check,second = comparison(*other)
            assert all(abs(x-y)<=F(1,10**12) for x,y in zip(poly,check,strict=True))
            for label,lower in DOMAINS:
                first,ends = results[lower]
                alt,other_ends = second[lower]
                for (gap,k,left,right),extra in zip(ends,other_ends,strict=True):
                    assert abs(gap-extra[0])<=F(1,10**12)
                    a,b = realize(k)
                    for score,data in zip((left,right),other,strict=True):
                        assert abs(score-sqrt(direct(data,a,b)))<=1e-12
                yield subset,tag,label,poly,first,alt,ends


def fmt(*args):
    return ' '.join(f'{float(x):.14e}' for x in args)


def report(inputs,stored):
    print('subset input class primary alternate decision q0 q1 q2')
    records = list(measure(inputs,stored))
    assert len(records)==8
    for subset,tag,name,poly,label,alt,_ in records:
        print(subset,tag,name,label,alt,label if label==alt else 'sensitive',fmt(*poly))
    print('subset input class end Q k A B main_rms both_rms delta_rms')
    for subset,tag,name,_,_,_,ends in records:
        for end,(gap,k,x,y) in zip(('min','max'),ends,strict=True):
            a,b = realize(k)
            print(subset,tag,name,end,fmt(gap,k,a,b,x,y,y-x))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from ranking_inputs import recover
    report(recover(),stages())
