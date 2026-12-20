"""No measurements. Check the full calculation on hand-built examples."""
from fractions import Fraction as Q
from aggregate import collect, derive
from extract import HEADER, project
from report import summary
from tables import tables
from verify_source import verify_rows


def triples(rows):
    return [list(map(str,(j,*row))) for j,row in enumerate(rows)]


def reject(text, n):
    try:
        summary(text,n)
    except (AssertionError, ValueError):
        return
    raise AssertionError('invalid certificate passed')


def test():
    rows = triples([('1.50',1,4,1,2),('1.5',2,2,4,1),('1.500',3,1,2,4),
                    ('1.499',4,1,2,4),('2.00',5,1,2,4)])
    groups = collect(rows)
    assert list(groups['integer']) == [2,1]
    assert len(groups['integer'][2]) == 4
    assert len(groups['reported'][Q(3,2)]) == 3
    recorded = derive(rows)
    assert 'repeat 3 8 64' in recorded
    result = summary(recorded,5)
    assert 'reported 3 1 3 3 599999 600000' in result
    assert 'joint 5 0 0 1 none 0' in result and 'primary incompatible' in result
    reject(recorded.replace('repeat 3 8 64','repeat 3 8 65',1),5)
    reject(recorded.replace('reported 3 2','reported 3 1'),5)
    reject(recorded.replace('edge 470','edge 555'),5)
    # End-to-end check with unrelated extra channels and known file positions.
    full = [','.join(HEADER)]
    for index,water,temp,a,b,c in rows:
        values = [index, 'example', water, temp]+['2']*125
        values[8], values[28], values[53] = a,b,c
        full.append(','.join(values))
    source = '\n'.join(full)
    assert project(source,5) == rows
    verify_rows(source.encode('ascii'),recorded,5)
    coverage, exclusions = tables(result,5)
    assert '3 | 1 | 3 | 3 | (59.9999, 60.0000]' in coverage
    assert 'Reported moisture | 1 (3)' in exclusions
    try:
        verify_rows(source.encode('ascii'),recorded.replace('edge 470 550 0 ', 'edge 470 550 3 '),5)
    except AssertionError:
        pass
    else:
        raise AssertionError('wrong source index accepted')

    unique = triples([(7,1,1,1,1),(8,1,4,1,1)])
    assert 'primary uninformative' in summary(derive(unique),2)
    # Pair product (21/19)^2 exactly meets the inclusive five percent tolerance.
    eq = triples([(2,4,441,361,361),(2,5,1,1,1)])
    r = summary(derive(eq),2)
    assert 'reported 1 1 2 2 49999 50000' in r and 'primary fits' in r
    # At 5% only the three-cycle violates the gain constraint.
    # Triangle product is (53/50)^6, and the largest pair product (53/50)^3.
    a = 53**2
    b = 50**2
    c = 50*53
    triangle = triples([(1,1,a,b,c),(1,1,c,a,b),(1,1,b,c,a)])
    assert '5 1 3 1 3' in summary(derive(triangle),3).splitlines()
    print('PASS grouping, two readers, table construction, exact boundary and four corruptions')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    test()
