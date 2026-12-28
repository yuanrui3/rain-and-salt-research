"""Enumerate every display pair allowed by the closed archive cells."""
from itertools import product
from reader_precision import HERE,Q,sha256,check,gather,PLAN

ADD='22fbb780c05c5f4a76d66d755bf09b33021f8a55adfb98c6291df42858c38d48'

def candidates(bounds,k):
    lo,hi,_=bounds
    return range(round(lo*k),round(hi*k)+1)

def report(article):
    for key,goal,table,source in gather(article):
        counts=[]
        directions=[]
        percentages=[]
        for n in range(3,12):
            k=10**n
            signs=[]
            certified=[]
            for x,y in product(*(candidates(s,k) for s in source)):
                cells=[(Q(2*m-1,2*k),Q(2*m+1,2*k)) for m in (x,y)]
                sign,ok,_=check(cells,goal)
                signs.append(sign)
                certified.append(ok)
            counts.append(len(signs))
            directions.append(all(signs))
            percentages.append(all(certified))
        def first(flags):
            return next((str(i+3) for i in range(9) if all(flags[i:])),'na')
        yield ' '.join([key,','.join(map(str,counts)),first(directions),first(percentages)])
        if goal is None or check(table,goal)[1]:
            continue
        for step in (-49,0,49):
            a,b=[sum(pair)/2 for pair in table]
            shift=Q(step,10**10)
            a-=shift
            b+=shift
            assert all(lo<x<hi for (lo,hi),x in zip(table,(a,b),strict=True))
            yield f'witness {key} {int(a*10**10)} {int(b*10**10)} {round(1000*(b/a-1))}'

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ReaderPrecisionPlan.md').read_bytes()).hexdigest()==PLAN
    assert sha256((HERE/'ReaderDigitsPlan.md').read_bytes()).hexdigest()==ADD
    print(*report(HERE),sep='\n')
