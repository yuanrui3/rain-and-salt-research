"""Recalculate packed lengths from a complete bit-plane count."""
from decimal import Decimal
from pathlib import Path
import re


def length(n,width):
    levels = 0
    while 2**levels<n:
        levels += 1
    low = width-levels
    markers = n
    zeros = (2**width-1)//2**low
    return (low*n+markers+zeros+7)//8


def verify(text,n,width):
    raw = (2*n-1)*width//8
    assert f'{n:,} records, {width}-bit integers' in text
    expected = {'Raw':raw,'Columns':length(n,width)+length(n-1,width),
                'Interleaved':length(2*n-1,width)}
    rows = [line for line in text.splitlines() if re.match(r'^\| (Raw|Columns|Interleaved) ',line)]
    assert len(rows)==3
    for line,(label,amount) in zip(rows,expected.items(),strict=True):
        name,cost,wrapped,saved,pct = (x.replace(',','').strip() for x in line[1:-1].split('|'))
        assert name==label
        if cost=='Unordered':
            assert name!='Raw' and wrapped==saved==pct=='—'
            continue
        assert int(cost)==amount and int(wrapped)==amount+6 and int(saved)==raw-amount
        assert pct.endswith('%')
        delta = abs(Decimal(pct[:-1])-Decimal(100)*(raw-amount)/raw)
        assert delta<=Decimal('.0005')


if __name__=='__main__':
    folder = Path(__file__).resolve().parent
    assert '| 2 | 32 | 0 | 10 | 30,723 | 245,780 | Fits |' in (folder.parent/'grid-cover/Results.md').read_text()
    verify((folder/'Results.md').read_text(),30723,32)
    print('PASS raw baseline, independent bit counts, wrapper costs and reductions')
