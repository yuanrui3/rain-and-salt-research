"""Cross-check the prose and the archive, including the mixed ordering at 8 cm."""
from decimal import Decimal as D
from view import HERE


def verify(text, excerpt, records):
    assert len(records) == 19
    for line in records[:2]:
        value = D(line.split()[-1])
        assert value > 0 and f'{value:.6f}' in text
    cases = {}
    for row in records[3:]:
        x, name, *fields, decision = row.split()
        r, travel, jac, dh, s, a, b, part, gap, fit = map(D,fields)
        assert abs(r+travel-D(x)) <= D('1e-9')
        assert 7 < r < D(x) and 0 < jac < 1 and dh > 0 and s > a > b
        assert abs((s-b)-gap) <= D('1e-9')
        assert abs((s-a)-part*gap) <= D('2e-9')
        assert abs(gap-fit) > D('3e-9')
        assert decision == ('fit' if fit > gap else 'transport')
        key = (float(x),name)
        assert key not in cases
        cases[key] = s,gap,fit,decision
        if key == (7.5,'power'):
            for value in (f'{r:.3f} cm', f'{10*travel:.2f} mm', f'{s:.3f}°', f'{b:.3f}°',
                          f'{100*part:.1f}%', f'{10*dh:.3f} mm'):
                assert value in text, value
            assert all(v in excerpt for v in (f'{10*travel:.2f} mm', f'{s:.3f}°', f'{b:.3f}°'))
    for x in (7.5,8,9,10,11,12,13,13.5):
        p, e = (cases[x,name] for name in ('power','exponential'))
        assert abs(abs(p[0]-e[0])-p[2]) <= D('1e-9') and p[2] == e[2]
        row = f'| {x} | {p[1]:.6f} | {e[1]:.6f} | {p[2]:.6f} |'
        assert text.count(row) == 1, row
        if x in (7.5,13.5):
            assert p[-1] == e[-1] == 'transport'
        elif x == 8:
            assert (p[-1],e[-1]) == ('fit','transport')
        else:
            assert p[-1] == e[-1] == 'fit'
    assert max(cases[13.5,name][1] for name in ('power','exponential')) < D('.003')
    assert '8 cm the answer depended on the fit' in text
    assert 'five other sampled sites' in excerpt


def run():
    records = (HERE/'sheet.txt').read_text().splitlines()
    text = (HERE/'Results.md').read_text()
    note, = [p for p in (HERE.parent/'Appendices.md').read_text().splitlines()
             if 'transport/Results.md' in p]
    verify(text,note,records)
    offset = (HERE/'offsets.txt').read_text().splitlines()[1:]
    assert len(offset) == 8
    cases = [r.split() for r in offset]
    assert cases[0][1:] == ['unsupported','transport/transport','transport/transport','0','0']
    assert cases[1][1:] == ['transport/transport','fit/transport','fit/fit','1','1']
    assert cases[-1][1:] == ['fit/fit','transport/transport','fit/fit','1','1']
    assert all(row[1:] == ['fit/fit']*3+['0','0'] for row in cases[2:7])
    assert '23 supported locations out of 24 queries' in (HERE/'Offsets.md').read_text()
    for word in ('0.656894', '3.011°', '2.12 mm', 'five other', '53.7%', '8 cm the answer'):
        try:
            verify(text.replace(word, '?'),note.replace(word, '?'),records)
        except AssertionError:
            continue
        raise AssertionError(word)
    print('PASS 16 cases, table, appendix and six corrupted figures or claims')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
