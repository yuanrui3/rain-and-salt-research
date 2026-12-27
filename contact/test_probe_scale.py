"""Independent rational interval endpoints and zero-error report controls."""
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from probe_scale import attributes,grid,bounds,quantized,ERRORS,BUDGETS


def main():
    root = Path(__file__).parent
    prior = {}
    columns = {'known':0,'near':1,'global':2}
    for line in (root/'probe-joint.txt').read_text().splitlines()[1:]:
        row = line.split()
        if row[1]=='8' and row[3]=='0':
            for label,k in [('8/8/8',6),('24',7)]:
                prior[row[0],label,columns[row[2]]] = (int(row[k]),int(row[k+3]))
    assert len(prior)==18
    for line in (root/'probe-scale.txt').read_text().splitlines()[1:]:
        mode,e,label,_,*counts = line.split()
        if e=='0' and label in ('8/8/8','24'):
            for k in range(3):
                assert tuple(map(int,counts[2*k:2*k+2]))==prior.pop((mode,label,k))
    assert not prior
    for mode in ('neural','reference','base'):
        for field in attributes(mode):
            g = grid(field)
            for e in ERRORS:
                den,edges = bounds(g,e)
                for sign,edge in zip((-1,1),edges,strict=True):
                    delta = F(sign*e,1020)
                    values = [min(F(1),max(F(0),F(float(x))+delta)) for x in field.flat]
                    assert all(F(v,den)==x for v,x in zip(edge.flat,values,strict=True))
                for widths in BUDGETS:
                    rows = quantized((den,edges),widths)
                    for j,b in enumerate(widths):
                        # Count how many half-step thresholds are at or below the endpoint.
                        for x,k in zip(edges[...,j].flat,rows[...,j].flat,strict=True):
                            y = 2*((1<<b)-1)*x
                            assert (2*int(k)-1)*den<=y<(2*int(k)+1)*den
    print('PASS rational intervals, code bins, and 18 archived zero-error comparisons')


if __name__=='__main__':
    main()
