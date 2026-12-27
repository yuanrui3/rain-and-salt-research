"""Minimum centres drawn from a physical restart family."""
from statistics import median
from patch_bits import fixture,load_model,family,trajectory,solve,TOL


def reach(y,i,t):
    lo,hi = i,len(y)
    while hi-lo>1:
        j = (lo+hi)//2
        if (y[j]-y[i]).max()<=t:
            lo = j
        else:
            hi = j
    return lo


def cover(y,t):
    if not t:
        changes = [0]+[i for i in range(1,len(y)) if (y[i]!=y[i-1]).any()]
        return [(i,i,j-1) for i,j in zip(changes,changes[1:]+[len(y)])]
    i = 0
    cells = []
    while i<len(y):
        center = reach(y,i,t)
        last = reach(y,center,t)
        cells.append((i,center,last))
        i = last+1
    return cells


def bits(n):
    return (n-1).bit_length()


def main():
    model = load_model()
    starts,_,e = fixture(model)
    out = {t:[] for t in TOL}
    for z,event in zip(starts,e['cold']):
        grid = family(z)
        rows,y = trajectory(z,event,grid,model)
        sizes = {t:len(cover(y,t)) for t in (*TOL,32)}
        for t,(n,_) in zip(TOL,solve(grid,rows,y),strict=True):
            out[t].append((sizes[t],n,sizes[2*t]))
    for t,data in out.items():
        sizes = [m for m,n,d in data]
        delta = [bits(m)-bits(n) for m,n,d in data]
        print(t,min(sizes),float(median(sizes)),max(sizes),bits(max(sizes)),
              sum(m>n for m,n,d in data),sum(v>0 for v in delta),max(delta),sum(d>n for m,n,d in data))


if __name__=='__main__':
    main()
