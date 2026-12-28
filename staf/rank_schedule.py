"""Check natural labels against the three-color certificate without gain."""
from collections import Counter
import numpy as np
from rank_gain_check import byte,L,U
from rank_graph import context,SEVEN
from rank_family import reduce_rows,independent
from rank_unknown import propagate,sweep
from rank_group import trace
from rank_budget import data_for
from rank_time import panels


def main():
    raw = data_for(panels())
    labels = (0,1,2,0,1,2,0,1,1,0,1,1,0,1,1)
    cells = []
    for p in range(64):
        lo = np.array([[byte(x*L) for x in row] for row in raw[:,:,p,0]])
        hi = np.array([[byte(x*U) for x in row] for row in raw[:,:,p,1]])
        cells.append((lo[0,:,None]<=hi[1])&(lo[1]<=hi[0,:,None]))

    def count(ids,only_schedule):
        hist = Counter()
        for i,j in np.argwhere(np.logical_and.reduce([cells[p] for p in ids])):
            a,b = context(i),context(j)
            if only_schedule and a%3!=b%3:
                continue
            x,y = raw[0,i,list(ids)],raw[1,j,list(ids)]
            hit = sweep(x,y)
            assert hit==(propagate(x,y) is not None)
            if hit:
                hist['all'] += 1
                hist['schedule'] += a%3==b%3
                hist['time'] += a//3==b//3
                hist['color'] += labels[a]==labels[b]
                hist['context'] += a==b
        return hist

    result = count(SEVEN,False)
    assert result['all']==1562 and result['color']==result['context']==0
    for k in ('schedule','time','color'):
        print(k,result[k])
    if result['schedule']:
        groups = trace(raw)
        designs = independent(reduce_rows(set().union(*(groups[i,i] for i in range(15)))))
        counts = [count(ids,True) for ids in sorted(designs)]
        assert sum(c['context']==0 for c in counts)==42
        print('schedule_successes',sum(c['schedule']==0 for c in counts))


if __name__=='__main__':
    main()
