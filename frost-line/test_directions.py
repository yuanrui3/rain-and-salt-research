"""Two manufactured ways that compatible projections can fail together."""
from fractions import Fraction as F
from directions import analyze


def run():
    common = [[(0,2)]*3,[(5,7)]*3]
    offset = common + [[(2,7),(2,7),(2,3)],[(2,4),(5,6),(2,7)],[(0,6),(1,5),(6,7)]]
    direction = common + [[(3,6),(0,6),(2,5)],[(1,4),(1,4),(5,6)],[(3,5),(0,1),(0,3)]]
    for rows,label,gap in [(offset,'offset_gap_at_witness',F(17,24)),
                           (direction,'direction_gap',F(1,4))]:
        for factor in (1,3):
            data = [[(F(a*factor+j),F(b*factor+j)) for j,(a,b) in enumerate(row)]
                    for row in rows]
            expected = gap*factor if label.startswith('offset') else gap
            assert analyze(data)==analyze(data[::-1])==(label,expected)
    assert analyze([[(F(0),F(1))]*3]*2)==('unresolved',0)
    print('PASS direction conflict, intercept conflict, changes of units, order and unresolved signs')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
