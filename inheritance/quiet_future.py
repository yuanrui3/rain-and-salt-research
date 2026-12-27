"""Exact future byte classes under both possible common goals."""
from quiet_storage import advance
from quiet_continue import maps
from quiet_cuts import cuts


def refine(b):
    s = 1<<b
    edges = [(advance(i,0),advance(i,s)) for i in range(s+1)]
    old = [int(2*i>=s) for i in range(s+1)]
    while True:
        yield old
        names = {}
        new = [names.setdefault((old[i],old[x],old[y]),len(names))
               for i,(x,y) in enumerate(edges)]
        if new==old:
            return
        old = new


def descriptor(f,labels):
    start,edges = f
    return labels[start],tuple(x for j,x in enumerate(edges,start)
                               if labels[j]!=labels[j+1])


def report(oracle=None):
    for b in (3,12):
        levels = list(refine(b))
        last = len(levels)-1
        selected = sorted({min(last,k) for k in (0,1,2,4,8,last)})
        totals = {t:(set(),set()) for t in selected}
        for i,(row,f) in enumerate(zip(cuts(b),maps(b),strict=True)):
            keys = tuple(sorted(x for x in row if x is not None))
            desc = {t:descriptor(f,levels[t]) for t in selected}
            if oracle:
                oracle(b,i,levels,keys,f,desc)
            for t,d in desc.items():
                single,both = totals[t]
                single.add(d)
                both.add((keys,d))
        for t,(single,both) in totals.items():
            print(b,t,last,len(set(levels[t])),len(single),len(both),
                  (len(single)-1).bit_length(),(len(both)-1).bit_length())


if __name__=='__main__':
    report()
