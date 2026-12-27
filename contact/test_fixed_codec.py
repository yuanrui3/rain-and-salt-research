"""Independent labeled path checks including an example of an unsafe horizon extension."""
from fixed_codec import Archive
from fixed_pair import EXAMPLES,HORIZONS
from itertools import product


def advance(n,p,z):
    return tuple(sorted([0,n,x+z])[1] for x in p)


def paths(n,p,b):
    front={p:()}
    for _ in range(b):
        front={advance(n,q,z):s+(z,) for q,s in front.items() for z in (-1,0,1)}
    return front


def rejected(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('Invalid input accepted')


def run(n,p,b,h,exhaust):
    enc=Archive(n,*p,b,h)
    # Fresh receiver, no access to the record or its endpoint.
    dec=Archive(n,*p,b,h)
    endpoints=paths(n,p,b)
    seen=set()
    signatures={}
    for q,history in endpoints.items():
        label=enc.encode(iter(history))
        seen.add(label)
        if exhaust:
            queries=[s for k in range(h+1) for s in product((-1,0,1),repeat=k)]
        else:
            lengths=sorted({0,h,min(h,q[0]+1),min(h,q[1]+1),min(h,n-q[0]+1),min(h,n-q[1]+1)})
            queries=[(z,)*k for k in lengths for z in (-1,1)]
            queries.append(tuple((1,0,-1,-1)[j%4] for j in range(h)))
        results=[]
        for suffix in queries:
            a,c=q
            for z in suffix:
                a,c=advance(n,(a,c),z)
            results.append(a-c)
            assert dec.query(label,iter(suffix))==a-c
        if exhaust:
            assert signatures.setdefault(tuple(results),label)==label
    assert seen==set(range(len(dec.reps)))
    assert enc.bits==dec.bits==(len(seen)-1).bit_length()
    rejected(dec.query,len(seen),())
    return len(endpoints)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    small=sum(run(n,p,b,h,True) for n in range(5) for p in product(range(n+1),repeat=2)
              for b in range(5) for h in range(n+1))
    large=sum(run(255,p,16,h,False) for p in set(EXAMPLES+tuple(p[::-1] for p in EXAMPLES)) for h in HORIZONS)
    a=Archive(255,1,0,16,4)
    lo=a.encode([1]*4+[0]*12)
    hi=a.encode([1]*5+[0]*11)
    assert lo==hi and a.query(lo,[-1]*4)==1
    rejected(a.query,lo,[-1]*5)
    longer=Archive(255,1,0,16,5)
    assert [longer.query(longer.encode([1]*k+[0]*(16-k)),[-1]*5) for k in (4,5)]==[0,1]
    for bad in (-1,True,1.0):
        rejected(a.query,bad,())
    for steps in ([0]*15,[0]*17,[1]*15+[2],[0]*15+[False]):
        rejected(a.encode,steps)
    rejected(a.query,lo,[2])
    rejected(Archive,2,3,1,0,1)
    print('PASS endpoint checks',small,large)
