"""Check the reported decisions and the distinction between two counts of seven."""
from decimal import Decimal as D
from pathlib import Path
from offset_threshold import bracket

HERE = Path(__file__).resolve().parent


def verify(text, report):
    rows = {}
    for line in report.splitlines()[1:]:
        name, p, sigma, *rest = line.split()
        assert rest[:3] == ['3']*3 and len(rest)==6
        key = name, int(p), D(sigma)
        assert key not in rows
        rows[key] = list(map(D, rest[3:]))
    assert len(rows)==12
    expected = []
    for name in ('Full','Noisy'):
        for p in (4,16,64):
            low = rows[name,p,D('.001')]
            high = rows[name,p,D('.01')]
            assert all(abs(x-10*y)<D('1e-8') for x,y in zip(low,high))
            expected.append('| '+' | '.join([name,str(p),*(f'{x:.3f}' for x in low)])+' |')
    assert expected == [x for x in text.splitlines() if x.startswith(('| Full |','| Noisy |'))]
    assert [sum(r[k]<1 for r in rows.values()) for k in range(3)] == [7,7,8]
    assert [key for key,v in rows.items() if v[0]>1>v[2]] == [('Full',4,D('.001'))]
    assert 'seven, seven and eight' in text


if __name__ == '__main__':
    text = (HERE/'Offset.md').read_text()
    data = (HERE/'offset.txt').read_text()
    verify(text, data)
    assert f"t ≈ {bracket(('Full',4,.001)):.3f}" in text
    for token in ('1.106 |','seven, seven and eight','1.1398606094'):
        assert text.count(token)+data.count(token)==1
        try:
            verify(text.replace(token,'0'), data.replace(token,'0'))
        except AssertionError:
            continue
        raise AssertionError('mutation missed')
    source = [s.split() for s in (HERE/'results.txt').read_text().splitlines()[1:]]
    full = [r for r in source if len(r)==19 and r[6]=='3']
    weak = [r for r in full if r[11]=='weak']
    flips = [r for r in source if len(r)==19 and r[12]=='True']
    assert len(full)==12 and len(weak)==len(flips)==7
    assert sum(r in flips for r in weak)==2
    print('PASS offset decisions, noise scaling, boundary and original overlapping groups')
