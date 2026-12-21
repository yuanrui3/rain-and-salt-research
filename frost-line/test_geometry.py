"""Synthetic boxes only."""
from fractions import Fraction as F

from geometry import solve
from check import check


def run():
    def exact(values):
        return [[(v,v) for v in row] for row in values]
    straight = exact([(1,5,1),(2,3,1),(3,1,1)])
    bent = exact([(1,1,1),(2,3,2),(3,4,6)])
    touching = [[(0,1),(1,3)],[(1,2),(0,1)],[(1,1),(1,1)]]
    examples = [(straight,True),(bent,False),(touching,True),
                (exact([(3,),(3,)]),True),(exact([(1,),(2,)]),True),
                (exact([(0,1),(1,0),(2,1)]),False),
                ([[(0,1),(0,1),(0,0)],[(1,2),(2,3),(1,1)],[(1,2),(4,5),(2,2)]],True)]
    for rows, expected in examples:
        transformed = [[(F(lo)*(i+2)-4,F(hi)*(i+2)-4)
                        for i,(lo,hi) in enumerate(r)] for r in rows]
        for case in (rows,transformed,rows[::-1],[r[::-1] for r in rows]):
            assert check(case,*solve(case)) == expected
    # Each plane separately admits a line. There is no joint line.
    toy = [[(1,3),(0,3),(4,5)],[(3,5),(1,3),(0,3)],
           [(4,5),(0,3),(1,3)],[(1,4),(4,5),(2,4)]]
    for i,j in [(0,1),(0,2),(1,2)]:
        pair = [[row[i],row[j]] for row in toy]
        assert check(pair,*solve(pair))
    assert not check(toy,*solve(toy))
    p,_ = solve(straight)
    _,cuts = solve(bent)
    for case in [(straight, p[:-1],{}), (straight,p[::-1],{}),
                 (bent,None,{}), (bent,None,dict.fromkeys(cuts,()))]:
        try:
            check(*case)
        except AssertionError:
            continue
        raise AssertionError('modified certificate passed')
    print('PASS 32 geometric tests and four rejected certificates')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
