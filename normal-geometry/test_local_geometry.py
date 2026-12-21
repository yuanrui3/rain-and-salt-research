"""Check trace preservation at both rank drops and a tight positive multiplier."""
from fractions import Fraction as F
from itertools import product
from local_bound import certified,response
from local_verify import eliminate


def main():
    lamps = ((1,0,2),(0,1,2),(-1,0,2))
    def moment(weights):
        h = [[sum(F(w*v[i]*v[j],15) for w,v in zip(weights,lamps))
              for j in range(3)] for i in range(3)]
        eliminate(h)
        assert sum(h[i][i] for i in range(3))==1
        assert h[2][2]-h[0][0]-h[1][1]==F(3,5)
        return h

    entire = moment((1,1,1))
    ends = [moment(w) for w in ((2,0,1),(0,2,1))]
    pure = [moment(w) for w in ((3,0,0),(0,3,0),(0,0,3))]
    assert sum(v*v for v in lamps[0])==5
    # Columns of the unnormalized factor have determinant four.
    assert lamps[0][0]*lamps[1][1]*(lamps[2][2]-lamps[2][0]*lamps[0][2])==4
    for i,j in product(range(3),repeat=2):
        assert 2*entire[i][j]==sum(h[i][j] for h in ends)
        for k in (0,1):
            assert 3*ends[k][i][j]==2*pure[k][i][j]+pure[2][i][j]
    # Q = 3C - 2I + ww^T with w=(2,1,-2), perpendicular to (1,0,1).
    q = (-1,2,-4,-4,-2,5)
    assert certified(q,3,-2)
    assert response(q,(1,0))==-2
    for sign in (1,-1):
        assert not certified(q,3+F(sign,1000),-2)
    print('PASS exact equal-elevation decomposition and non-diagonal sharp bound')


if __name__=='__main__':
    main()
