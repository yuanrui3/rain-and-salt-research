"""Fixed-archive lookup at multiple issue times with two action branches."""
from itertools import permutations
from evidence import classify, Source

ARCHIVE=((0,'C',3,4,6),(1,'D',2,2,6),(2,'C',2,2,6),(3,'C',4,5,6),(4,'C',4,4,5))
REQUESTS=(('C',4,0),('D',2,1),('C',2,1),('C',4,1),('C',2,0),('D',2,0))
MODES=('neither','branch','origin','both')


def allowed(record,origin):
    i,h,issue,available,end=record
    node=Source(str(i),'weather_forecast',end,available,issue)
    return classify([node],(node.name,),origin,6)[0]=='forecast'


def select(records,h,t):
    options=[r for r in records if r[1]==h and r[4]==6 and r[2]<=r[3]<=t]
    if not options:
        raise ValueError('no match')
    latest=max(r[2] for r in options)
    winner,=[r for r in options if r[2]==latest]
    assert allowed(winner,t)
    return winner[0]


def visit(order,mode):
    assert mode in MODES
    cache={}
    result={}
    for h,t,a in order:
        key=(h,6,t if mode in ('origin','both') else None,a if mode in ('branch','both') else None)
        if key not in cache:
            cache[key]=select(ARCHIVE,h,t)
        result[h,t,a]=cache[key]
    return result


def report():
    target={q:select(ARCHIVE,*q[:2]) for q in REQUESTS}
    print('key orders wrong unavailable stale disagree both_wrong_equal')
    for mode in MODES:
        tally=[0]*6
        for order in permutations(REQUESTS):
            ids=visit(order,mode)
            wrong={q for q in ids if ids[q]!=target[q]}
            late={q for q in wrong if not allowed(ARCHIVE[ids[q]],q[1])}
            pairs=[(q,(*q[:2],1)) for q in ids if q[2]==0]
            flags=[True,bool(wrong),bool(late),bool(wrong-late),
                   any(ids[a]!=ids[b] for a,b in pairs),
                   any(a in wrong and ids[a]==ids[b] for a,b in pairs)]
            tally=[n+int(v) for n,v in zip(tally,flags,strict=True)]
        print(mode,*tally)


if __name__=='__main__':
    report()
