"""Check the two forecast paragraphs against the independent numerical reports."""
from decimal import Decimal as D
from pathlib import Path


def data(text):
    return [[v.strip() for v in line.strip('|').split('|')]
            for line in text.splitlines() if line.startswith('| ')]


def check(paper,forecast,finite):
    body = paper.split('**Saving before the forecast is known.**')[1].split('#### How lighting')[0]
    first,second = body.split('**Precision of the shared table.**')
    rows = {v[0]:v for v in data(forecast) if len(v)==6 and v[-1] in ('impossible','feasible')}
    assert rows['1'][2]==rows['1'][3]
    for value in (rows['1'][1],rows['1'][2],rows['1'][4],rows['2'][4]):
        assert first.count(value)==1
    assert '45,247 available' in first
    assert '−2, −3 and −4 °C' in first
    records = {v[0]:v for v in data(finite) if len(v)==7}
    worst = [records[f'Both {p}'][4] for p in (16,24,32,48)]
    expected = ', '.join(worst[:3])+' and '+worst[3]+' timestamps'
    assert expected in second and '16, 24, 32 and 48 bits' in second
    assert records['Heats 48'][4]=='2' and records['Edges 48'][4]=='3'
    assert 'restored heats alone retained' in second and 'boundaries alone broke' in second
    hi = D(records['Both 48'][-1].strip('[]').split(', ')[-1])
    assert hi<D('1.885e-11') and 'below 1.885 × 10⁻¹¹' in second
    seen = [v[2:] for v in data(finite) if len(v)==4 and v[1]=='All']
    assert len(seen)==13 and len(set(map(tuple,seen)))==1
    assert 'all 13 configurations to twelve decimal places' in second


def test(paper,forecast,finite):
    check(paper,forecast,finite)
    for old in ('48,963','51,574','30,891','27,217','9, 4, 3 and 3','1.885 × 10⁻¹¹','13 configurations'):
        assert old in paper
        try:
            check(paper.replace(old,'0'),forecast,finite)
        except AssertionError:
            continue
        raise AssertionError('Altered paper accepted')
    print('PASS paper statements and seven deliberate mutations')


if __name__=='__main__':
    root = Path(__file__).resolve().parents[1]
    test((root/'PAPER.md').read_text(),(root/'forecast-branch/Results.md').read_text(),
         (root/'finite-save/Results.md').read_text())
