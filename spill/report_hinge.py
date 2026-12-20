"""Replay the frozen single-break comparison, retaining both arithmetic paths."""
from math import sqrt

from hinge import bounds, replay
from hinge_check import audit
from ranking import LO, HI, classify, realize
from report_ranking import fmt, rows, stages, verify_old

CLASSES = (('decreasing_slope',LO),('increasing_slope',HI),('either',None))


def score(pair):
    return bounds(*pair,audit(*pair))


def witnesses(pair,other,ends):
    records = []
    for gap,k,t in ends:
        a,b = realize(k)
        assert 0<=t<=1 and (k or t==0)
        x,y = (replay(arm,k,t) for arm in pair)
        assert y-x==gap*a*a
        u,v = sqrt(x),sqrt(y)
        for arm,val in zip(other,(u,v),strict=True):
            assert abs(val-sqrt(replay(arm,k,t)))<=1e-12
        records.append((gap,k,t,a,b,u,v,v-u))
    return records


def measure(inputs,stored):
    for subset in ('all','omit30'):
        for i,tag in enumerate(('continuous','byte')):
            primary,other = (rows(inputs,p,i,subset=='omit30') for p in (0,1))
            for pair in (primary,other):
                verify_old(pair,stored,subset,tag)
            n,first = score(primary)
            m,second = score(other) if other!=primary else (n,first)
            for name,K in CLASSES:
                x,y = first[K],second[K]
                label = classify(x[0][0],x[1][0])
                alt = classify(y[0][0],y[1][0])
                witnesses(other,primary,y)
                yield subset,tag,name,n,m,label,alt,witnesses(primary,other,x)


def report(inputs,archive):
    results = list(measure(inputs,archive))
    assert len(results)==12
    print('subset input class n_primary n_alternate primary alternate decision')
    for subset,tag,name,n,m,label,alt,_ in results:
        print(subset,tag,name,n,m,label,alt,label if label==alt else 'sensitive')
    print('subset input class end Q k t A B main_rms both_rms delta_rms')
    for subset,tag,name,_,_,_,_,records in results:
        for key,row in zip(('min','max'),records,strict=True):
            print(subset,tag,name,key,fmt(*row))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from ranking_inputs import recover
    report(recover(),stages())
