"""No measured survey values. Check all five rules on artificial trajectories."""
from fractions import Fraction as Q
from archive import CELLS
from updates import means, forecasts, checked, transfer


def rejects(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError('invalid case')


def run():
    grid = {(soil,p,t):tuple((Q(t+delta+(5 if soil=='L' else 0)),Q(2))
                             for delta in (-1,0,1)) for soil,p,t in CELLS}
    height = means(grid,0)
    area = means(grid,1)
    assert len(list(checked(height)))==27
    for (soil,p,t),prediction in checked(area):
        assert set(prediction.values())=={Q(2)}
    x = forecasts(height,'L','R1',8)
    assert list(x.values())==[8,9,13,12,13]
    changed = height.copy()
    changed['L','R1',8] = Q(0)
    assert forecasts(changed,'L','R1',8)==x
    changed['L','R1',7] = Q(20)
    assert list(forecasts(changed,'L','R1',8).values())==[8,9,13,20,21]
    donors = [{4:Q(10),5:Q(6),6:Q(1)}, {4:Q(4),5:Q(1),6:Q(2)}]
    assert transfer(donors,4,6,Q(1))==(Q(3,2),1,Q(-9,2))
    # A middle correction may cross zero. Clipping would change the endpoint.
    rise = {4:Q(2),5:Q(0),6:Q(4)}
    assert transfer([rise,rise],4,6,Q(1))==(4,1,3)
    rejects(transfer,donors,6,6,Q(1))
    rejects(transfer,donors,4,8,Q(1))
    rejects(transfer,donors[:1],4,6,Q(1))
    rejects(transfer,donors,4,6,1.0)
    rejects(means,{},0)
    bad = grid.copy()
    bad[CELLS[0]] = ((Q(1),Q(2)),)*3
    rejects(means,bad,1)
    rejects(forecasts,height,'L','R1',5)
    print('PASS invented trajectories, 54 group checks, unobserved updates and seven invalid designs')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
