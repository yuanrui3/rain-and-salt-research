"""Recompute the reader-facing table from the integer bounds."""
from pathlib import Path
from fractions import Fraction as Q

HERE = Path(__file__).resolve().parent


def test():
    text = (HERE/'ContinuationResults.md').read_text()
    lines = [r.split() for r in (HERE/'continuation.txt').read_text().splitlines()]
    for name in ('Dry','Hold','Wash','Left','Right','Clear','Primary'):
        group = [r for r in lines if (r[0]==name if name!='Primary' else
                 r[0]=='Dry' and r[1]=='1' and r[3]=='levels')]
        assert len(group) == (13 if name=='Primary' else 260)
        assert all(r[4:6]==['yes','yes'] for r in group)
        bounds = [tuple(Q(int(t),2**64) for t in r[10:14]) for r in group]
        larger = sum(c-b > Q(1,10**9) for a,b,c,d in bounds)
        assert larger == sum(d-a > Q(1,10**9) for a,b,c,d in bounds)
        maxima = [max(v) for v in zip(*[(a,b,c,d,c-b,d-a) for a,b,c,d in bounds],strict=True)]
        if name=='Primary':
            assert larger==13 and '2.23 × 10⁻⁷' in text
            assert all(format(float(z),'.2e')=='2.23e-07' for z in maxima[-2:])
            continue
        for values in (maxima[::2],maxima[1::2]):
            cells = ['0' if not v else format(float(v),'.8f') for v in values]
            assert '| '+' | '.join([name,str(larger),*cells])+' |' in text
    from continuation import pieces, EVENTS
    lower = []
    for event in EVENTS:
        tiles,bounds = pieces(event)
        assert len(tiles) == 16 and len(bounds) == 136
        if event == 'Clear':
            assert set(bounds.values()) == {0}
        else:
            lower.append(min(bounds.values()))
    assert len(lower) == 5 and min(lower) > 0
    assert format(min(lower)/(221*2**128),'.2e') == '1.85e-07'
    assert '1.85 × 10⁻⁷' in text
    print('PASS continuation table and primary maximum')


if __name__ == '__main__':
    test()
