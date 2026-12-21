"""Build small artificial streams and detect archive corruption."""
from fractions import Fraction as F
from integer_gap import collect_exact
from integer_grid import enclose
from integer_audit import verify
from integer_score import assess
from integer_report import parse, report, scaled


def archive():
    z = (0.,0.,1.)
    a = ([z],[1/16])
    b = ([z],[0])
    rows = ['triplets '+'f'*64]
    for w,pair in ((5,(b,a)),(0,(a,b))):
        model = collect_exact([pair])
        (lo,hi),size,atoms = model
        record = enclose(model)
        verify([pair], model, record)
        low,high,idx,guard,margin = record
        values = [F(x,2**80) for x in (lo,hi,size)]
        rows.extend([' '.join(map(str,('model',w,len(atoms),*values))),
                     f'grid {w} {idx} {guard} {margin}',
                     f'maximum {w} {low} {high} {assess(low,high)}'])
    return rows


def check():
    rows = archive()
    raw = '\n'.join(rows)
    data = parse(raw)
    assert data['5'][-1]=='win' and data['0'][-1]=='witness'
    assert 'At least one grid axis' in report(raw)
    assert 'Area wins' in report(raw)
    assert scaled(-F(1,10**16),False)=='−0.00000001'
    assert scaled(-F(1,10**16),True)=='0.00000000'
    for i,j,bad in [(0,1,'invalid'), (1,2,'2000'), (2,2,'16385'), (2,3,'0'),
                    (2,4,'0'), (3,2,'0'), (4,1,'5'), (6,4,'win')]:
        edited = rows.copy()
        tokens = edited[i].split()
        tokens[j] = bad
        edited[i] = ' '.join(tokens)
        try:
            parse('\n'.join(edited))
        except ValueError:
            continue
        raise AssertionError('corruption accepted')
    print('PASS constructed full grids, report, directed rounding and eight corruptions')


if __name__ == '__main__':
    check()
