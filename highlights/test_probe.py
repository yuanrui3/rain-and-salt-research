"""Exact certificate for an added light in the published scalar example."""
from fractions import Fraction as Q
from itertools import product
import numpy as np
from study import fixture


def check():
    patch,clock = fixture('surface')
    local,_ = fixture('local')
    assert np.array_equal(patch,local)
    positions = list(product(range(8),repeat=2))
    witness = {(3,0):-31,(4,0):25,(0,1):7,(7,7):-1}
    column = {(3,0):-6,(3,1):7,(3,7):-1}
    for weights in (witness,column):
        for k in (0,1,2):
            assert sum(w*(1,x,y)[k] for (x,y),w in weights.items()) == 0
    for rank in (0,40,59,99):
        q = Q(rank*(rank+1),16384)
        assert clock[rank] == rank*(rank+1)
        target = {}
        residual = {}
        for x,y in positions:
            i = 8*y+x
            A = Q(1,2) if i<4 else Q(1,4)
            B = Q(1+x,32)
            original = A+B*q
            assert original == Q(float(patch[rank,i]))
            target[x,y] = original/A
            assert original == A*target[x,y]
            affine = 1+q*(2*(x+1)+Q(-39+2*x+8*y,16))/16
            residual[x,y] = target[x,y]-affine
            if i >= 4:
                assert target[x,y] == 1+q*(x+1)/8
            raised = original+original/4
            alternative = original+A*affine/4
            assert 0 < original < min(raised,alternative) <= max(raised,alternative) < 1
            assert (raised-alternative)*4/A == residual[x,y]
            assert raised == original+A*target[x,y]/4
        def bound(weights):
            return abs(sum(w*target[p] for p,w in weights.items()))/sum(map(abs,weights.values()))
        assert max(map(abs,residual.values())) == bound(witness) == q*31/256
        assert bound(column) == q*3/28


if __name__ == '__main__':
    check()
    print('PASS affine probe certificate and ordinary-cell control')
