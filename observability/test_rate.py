"""Invented frost states only. Check cumulative bounds without any fitted model."""
from itertools import product
import math
import numpy as np

from rate import UP, bounds, check, primitive, turn


def close(a,b):
    np.testing.assert_allclose(a,b,atol=1e-12,rtol=0)


def run():
    x = np.array([0.,.05,.4,.75,1.])
    dx = np.diff(x)
    mids = (x[1:]+x[:-1])/2
    # Midpoint quadrature is exact for each affine speed bound.
    scalar = .16*(.9+1.224*mids)*dx
    angular = .14*1.20*(1.38+.73*3.6*(2/math.sqrt(27))*mids)*dx
    close(np.diff(primitive(x,1)),scalar)
    close(np.diff(primitive(x,3)),angular)
    assert angular.sum() < .32 and .42 > .16*(.90+1.224)
    close(.09+.42+scalar.sum(),.75192)
    paths = .09+.42*x + np.column_stack((np.zeros(16),np.cumsum(
        scalar*np.array(list(product((-1,1),repeat=4))),axis=1)))
    for coeff in product((-1.,0.,1.),repeat=5):
        c = np.array(coeff)
        interval, solutions = bounds(x,c[:,None])
        scores = paths@c
        close(interval,[scores.min(),scores.max()])
        close(solutions[:,:,0]@c,interval)

    close(turn(UP,-UP,.2),[math.sin(.2),0.,math.cos(.2)])
    close(turn(UP,UP,.2),UP)
    close(turn(UP,np.zeros(3),.2),UP)
    close(turn(UP,np.array([.1,0.,1.]),.2),np.array([.1,0.,1.])/math.sqrt(1.01))
    for dim in (1,3):
        bounds(np.array([0.]),np.ones((1,dim)))
    rng = np.random.default_rng(1407)
    for _ in range(64):
        c = rng.normal(size=(5,3))
        interval, solutions = bounds(x,c)
        for curve in solutions:
            cross = np.linalg.norm(np.cross(curve[1:],curve[:-1]),axis=1)
            cos = (curve[1:]*curve[:-1]).sum(axis=1)
            assert np.all(np.arctan2(cross,cos) <= angular+1e-12)
        # Attaining vectors for the relaxed problem need not have unit length.
        weights = np.array([sum(c[i:]) for i in range(1,5)])
        moves = angular[:,None]*weights/np.linalg.norm(weights,axis=1)[:,None]
        path = np.vstack((UP,UP+np.cumsum(moves,axis=0)))
        close([np.sum(c*(2*UP-path)),np.sum(c*path)],interval)
    for impossible in (np.array([[.09],[.99]]),np.array([UP,[1.,0.,0.]])):
        try:
            check(np.array([0.,1.]),impossible)
        except AssertionError:
            continue
        raise AssertionError('impossible trace allowed')
    print('PASS 3888 scalar vertex scores, 64 vector cases, anchors and antipodes')


if __name__ == '__main__':
    run()
