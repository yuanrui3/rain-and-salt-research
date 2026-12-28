"""Exact decimal reporting intervals for the article's two weight rows."""
from decimal import Decimal
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
PLAN='90e4e7a6b0d500507736bdf662b2db3b502a40f59a5116a401979c1956da0b9e'
FIELDS=('ice','error','rough','normal')
GOALS=(-79,None,165,181)

def cell(s):
    x=Q(s)
    r=Q(10)**Decimal(s).as_tuple().exponent/2
    return x-r,x+r

def gather(article):
    p=article.parent/'penalties'
    weather=[row.split() for row in (p/'weather.txt').read_text().splitlines()]
    stage=[row.split() for row in (p/'stages.txt').read_text().splitlines()]
    paper=(article/'ShortPaper.md').read_text().splitlines()
    for i,(key,goal) in enumerate(zip(FIELDS,GOALS,strict=True)):
        source=[]
        table=[]
        for col,(name,label) in enumerate([('main','Lower weight'),('both','Higher weight')]):
            shown,=[row for row in paper if row.startswith('| '+label+' |')]
            number=shown.split('|')[i+2].strip()
            assert len(number.split('.')[1])==8
            table.append(cell(number))
            if key=='error':
                data,=[r[6] for r in weather if r[:3]==['errors',name,'average']]
                ref=data
            else:
                data,=[r[-1] for r in weather if r[:3]==['modes',name,key]]
                field=key if key=='ice' else 'byte_'+key
                ref,=[r[3+col] for r in stage if r[:3]==['rms','all',field]]
            low=max(cell(ref)[0],cell(data)[0])
            high=min(cell(ref)[1],cell(data)[1])
            assert 0<table[-1][0]<=low<=high<=table[-1][1]
            source.append((low,high,Q(ref)))
        yield key,goal,table,source

def check(pair,goal):
    (a,b),(c,d)=pair
    direction=(d<a if goal==-79 else c>b)
    if a<=0:
        return direction,False,None
    limits=(100*(c/b-1),100*(d/a-1))
    ok=goal is not None and limits[0]>Q(2*goal-1,20) and limits[1]<Q(2*goal+1,20)
    return direction,ok,limits

def display(source,n):
    k=10**n
    pair=[]
    definite=True
    for lo,hi,value in source:
        code=round(value*k)
        definite &= round(lo*k)==code==round(hi*k)
        pair.append((Q(2*code-1,2*k),Q(2*code+1,2*k)))
    return definite,pair

def summarize(article):
    for key,goal,table,source in gather(article):
        for kind,pair in [('table',table),('archive',[s[:2] for s in source])]:
            sign,head,ends=check(pair,goal)
            if kind=='archive':
                assert sign and (goal is None or head)
            yield ' '.join([key,kind,str(int(sign)),'na' if goal is None else str(int(head)),
                         *(f'{float(v):.10f}' for v in ends)])
        codes=[]
        for n in range(3,12):
            definite,pair=display(source,n)
            if n==8:
                assert pair==table
            sign,head,_=check(pair,goal)
            codes.append('?' if not definite else 'P' if head else 'D' if sign else '-')
        yield key+' digits '+''.join(codes)

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ReaderPrecisionPlan.md').read_bytes()).hexdigest()==PLAN
    print(*summarize(HERE),sep='\n')
