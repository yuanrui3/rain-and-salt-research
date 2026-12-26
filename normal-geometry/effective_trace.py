"""Canonical material inputs and counted changes along a monotone path."""


def symbol(j,f):
    if not (0<=j<=255 and 0<=f<=255):
        raise ValueError('Invalid byte')
    return (0,0) if j<=10 or f==0 else (min(j,240),f)


def walk(initial,groups):
    live = [list(map(int,p)) for p in initial]
    reached = set(map(tuple,live))
    flags = []
    for _,_,events in groups:
        old = {k:tuple(live[k]) for k,c,j in events}
        for k,c,j in events:
            assert live[k][c]==j+1
            live[k][c] = j
        changed = False
        for k,before in old.items():
            after = tuple(live[k])
            reached.add(after)
            a,b = symbol(*before),symbol(*after)
            assert a[0]>=b[0] and a[1]>=b[1]
            changed |= a!=b
        flags.append(changed)
    return flags,reached,list(map(tuple,live))
