"""Changed symbols between two path indices, oriented reference to decoded."""
from bisect import bisect_right


def history(initial,events):
    rows = [[(0,s)] for s in initial]
    for j,step in enumerate(events,1):
        if not step:
            raise ValueError('Empty canonical cut')
        for k,before,after in step:
            if not 0<=k<len(rows):
                raise ValueError('Unknown observation')
            position,current = rows[k][-1]
            if position==j or current!=before or before==after:
                raise ValueError('Broken history')
            if any(x<y for x,y in zip(before,after,strict=True)):
                raise ValueError('Nonmonotone path')
            rows[k].append((j,after))
    return rows


def delta(events,i,j):
    if not 0<=min(i,j)<=max(i,j)<=len(events):
        raise ValueError('Invalid path index')
    changes = {}
    for step in events[min(i,j):max(i,j)]:
        for k,before,after in step:
            if k in changes:
                start,prior = changes[k]
                assert prior==before
            else:
                start = before
            changes[k] = start,after
    if i>j:
        return {k:(b,a) for k,(a,b) in changes.items()}
    return changes


def verify(rows,events,i,j,changes):
    def at(k,x):
        row = rows[k]
        return row[bisect_right(row,x,key=lambda item:item[0])-1][1]
    keys = {k for row in events[min(i,j):max(i,j)] for k,_,_ in row}
    assert keys==changes.keys()
    for k in keys:
        assert changes[k]==(at(k,i),at(k,j)) and at(k,i)!=at(k,j)
