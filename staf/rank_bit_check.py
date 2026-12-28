"""Independent label reconstruction, direct lower witnesses and cell inversion."""
from pathlib import Path
import numpy as np
from rank_time import panels
from rank_budget import data_for
from rank_budget_check import reject
from rank_gain_check import byte,invert
from rank_frontier_check import conflict
from rank_bit import L,U,trace


def groups(name):
    def key(idx):
        time = idx//96
        step = (idx//2)%3
        return dict(none=0,time_bit=time==4,schedule_bit=step==2,
                    both=(time==4,step==2),time=time,schedule=step)[name]
    labels = [key(i) for i in range(480)]
    return np.equal.outer([labels.index(k) for k in labels],[labels.index(k) for k in labels])


def upper_bound(raw,selected,allowed):
    possible = allowed.copy()
    for p in selected:
        lower = np.array([[byte(x*L) for x in row] for row in raw[:,:,p,0]])
        upper = np.array([[byte(x*U) for x in row] for row in raw[:,:,p,1]])
        possible &= ((lower[0,:,None]<=upper[1])&(lower[1]<=upper[0,:,None]))
    for i,j in np.argwhere(possible):
        a,b = raw[0,i,list(selected)],raw[1,j,list(selected)]
        assert not invert(a,b)
        # Inversion above ends at an open endpoint. Check equality separately.
        assert any(byte(U*max(x[0],y[0]))>byte(U*min(x[1],y[1])) for x,y in zip(a,b))
    return int(possible.sum())


def main():
    raw = data_for(panels())
    records,_ = trace(raw)
    report = Path(__file__).with_name('rank-bit.txt').read_text().splitlines()[1:]
    for line,rows in zip(report,records,strict=True):
        name,n,size,*parts = line.split()
        allowed = groups(name)
        assert allowed.sum()==int(n)
        minimal = set()
        for m in sorted(rows,key=lambda v:(v.bit_count(),v)):
            if any(k&m==k for k in minimal):
                continue
            g,i,j = rows[m]
            assert L<=g<=U and allowed[i,j]
            assert conflict(raw[0,i],raw[1,j],g)==m
            minimal.add(m)
        if size=='impossible':
            assert 0 in minimal
            continue
        selected = list(map(int,parts[3:]))
        assert len(set(selected))==len(selected)==int(size)
        assert reject(minimal,len(selected)-1)
        admitted = upper_bound(raw,selected,allowed)
        print(name,'verified_constraints',len(minimal),'screened_in',admitted,'rejected_size',len(selected)-1)


if __name__=='__main__':
    main()
