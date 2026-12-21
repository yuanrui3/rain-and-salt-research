"""Check distinct survey supports, units and the conclusions stated in prose."""
from decimal import Decimal as D, ROUND_FLOOR, ROUND_CEILING
from pathlib import Path

HERE = Path(__file__).resolve().parent


def validate(report, appendix):
    raw = (HERE/'results.txt').read_text(encoding='ascii').splitlines()
    values = [s.split() for s in raw[2:]]
    table = [[x.strip() for x in line.split('|')[2:-1]]
             for line in report.splitlines() if line.startswith('| ')][1:]
    assert len(values) == len(table) == 4
    for source, row in zip(values,table,strict=True):
        assert row == [source[2], *(f'{D(v):.3f}' for v in source[3:5])]
    # Independent conversion from the printed cubic-metre figures.
    s = D('0.044903')*1000
    assert abs(D(values[0][3])-D(2).sqrt()*s) <= D('5.1e-10')
    assert all(D(v[3]) == 0 for v in values[2:])
    assert D(values[1][3])>0
    a,b = [D(v) for v in values[1][5:]]
    lo = a.quantize(D('.0001'), rounding=ROUND_FLOOR)
    hi = b.quantize(D('.0001'), rounding=ROUND_CEILING)
    assert f'between {lo} and {hi} L' in report
    assert f'at least {lo:.2f} litres' in report
    assert f'at least {lo:.2f} L' in appendix
    assert '65.25 L' in report and '44.903 L' in report
    assert 'lower bound is **zero**' in report
    assert 'nine post-pass visits' in appendix and 'lower bound to zero' in appendix
    assert '12 post-pass surveys' in appendix


def run():
    report = (HERE/'Results.md').read_text(encoding='utf8')
    appendix, = [s for s in (HERE.parent/'Appendices.md').read_text(encoding='utf8').splitlines()
                 if '(traffic-spectrum/Results.md)' in s]
    validate(report,appendix)
    for i,word in [(0,'11.7219'),(0,'44.903'),(0,'158.875'),(0,'**zero**'),
                   (1,'nine post-pass'),(1,'11.72 L'),(1,'12 post-pass')]:
        docs = [report,appendix]
        assert word in docs[i]
        docs[i] = docs[i].replace(word,'altered')
        try:
            validate(*docs)
        except AssertionError:
            continue
        raise AssertionError(word)
    print('PASS four graph bounds, litres, appendix and seven rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
