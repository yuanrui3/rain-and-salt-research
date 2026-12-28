"""Recover individual sum-of-squares pieces without cancelling common cells."""
from collections import Counter
from clip_region import cells,segments,scan,F,np


def recover():
    unit,groups,arms,t = cells()
    lo,hi = unit//64,unit*16
    for j,schedules in enumerate((((0,1),(2,3)),((0,1),(2,3),(0,3),(2,1)),((0,3),(2,1)))):
        aggregate = list(segments(groups[j],lo,hi))
        roots,flat = scan(aggregate,unit)
        assert not flat and all(k=='cross' for _,_,k in roots)
        pieces = []
        for y in arms:
            entries = Counter()
            for i,k in schedules:
                for row in np.column_stack([y[:,i],y[:,k],t]).tolist():
                    entries[tuple(row)] += 1
            rows = [(n,tuple(int(F(x)*unit) for x in row)) for row,n in entries.items()]
            pieces.append(iter(segments(rows,lo,hi)))
        current = [next(it) for it in pieces]
        intervals = []
        for l,r,p in aggregate:
            for h,it in enumerate(pieces):
                if current[h][1]==l:
                    current[h] = next(it)
            assert all(a<=l<r<=b for a,b,_ in current)
            u,v = (entry[2] for entry in current)
            assert tuple(a-b for a,b in zip(u,v))==p
            intervals.append((l,r,u,v))
        yield unit,20992*len(schedules)*unit**2,intervals,roots


if __name__=='__main__':
    for u,d,p,r in recover():
        print(len(p),len(r))
