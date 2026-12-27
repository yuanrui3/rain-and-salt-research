"""Count and recover all signed-dose responses at a single internal marker."""
from marked import counts
from marked_both import total


def size(n):
    t = n*(n+1)//2
    q = n*(n+1)*(2*n+1)//6
    return n+1+(t+1)*q+(n+q-t)*t


def descriptors(n):
    for c in range(n+1):
        yield (c,)
    for h in range(1,n+1):
        for c in range(n-h+1):
            for w in range(n+1):
                for a in range(n-w+1 if w else 1):
                    for shift in range(w-n,n-h+1):
                        yield c,h,w,a,shift


def query(desc,x,dose):
    if len(desc)==1:
        return desc[0]
    c,h,w,a,shift = desc
    lift = min(w,max(0,x-a))
    return c+min(h,max(0,lift+dose-shift))


def recover(n,rows):
    c = rows[0][0]
    h = rows[0][-1]-c
    if h==0:
        return (c,)
    edges = [r.index(c+1)-1-n for r in rows]
    w = edges[0]-edges[-1]
    a = edges.index(edges[0]-1)-1 if w else 0
    return c,h,w,a,edges[0]


if __name__=='__main__':
    for n in [*range(11),16,31,63,127,255,1023,65535]:
        v = size(n)
        ordinary = counts(n)[0]
        print(n,v,*[(x-1).bit_length() for x in (total(n),v,ordinary**2)],2*(ordinary-1).bit_length())
