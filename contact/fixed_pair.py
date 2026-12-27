"""Known starting pair with bounded past and bounded shared continuations."""
from itertools import combinations

EXAMPLES=((0,0),(1,0),(16,0),(128,127),(144,111),(254,239),(255,0))
HORIZONS=(0,4,5,16,255)


def step(n,p,z):
    return tuple(min(n,max(0,x+z)) for x in p)


def reachable(n,p,b):
    states={p}
    for _ in range(b):
        states |= {step(n,q,z) for q in states for z in (-1,1)}
    return states


def key(n,q,h):
    a,b=q
    return (a-b,None if a==b or h<=min(q) and max(q)<=n-h else min(q))


def gap(n,q,z):
    x,y=step(n,q,z)
    return x-y


def witness(n,states,old,h):
    for a,b in combinations(sorted(states),2):
        if key(n,a,old)==key(n,b,old) and key(n,a,h)!=key(n,b,h):
            for t in range(old+1,h+1):
                for z in (-t,t):
                    if gap(n,a,z)!=gap(n,b,z):
                        return a,b,z,gap(n,a,z),gap(n,b,z)
            raise AssertionError('missing distinguishing suffix')


def report():
    for p in dict.fromkeys(EXAMPLES+tuple(q[::-1] for q in EXAMPLES)+((0,250),(0,249))):
        states=reachable(255,p,16)
        counts=[len({key(255,q,h) for q in states}) for h in HORIZONS]
        print(p,len(states),counts,[(k-1).bit_length() for k in counts])
        for i in range(1,len(counts)):
            if counts[i]>counts[i-1]:
                print('  to',HORIZONS[i],witness(255,states,HORIZONS[i-1],HORIZONS[i]))


if __name__=='__main__':
    report()
