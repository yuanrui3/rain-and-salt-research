"""Group the predeclared decisions and scalar errors."""
from pathlib import Path
from collections import Counter
from continuation import pieces, EVENTS, S, POINTS

HERE = Path(__file__).resolve().parent


def summary(lines):
    rows = [line.split() for line in lines]
    assert len(rows) == 1560
    for group in ['Primary',*EVENTS]:
        part = [r for r in rows if (r[0] == group if group != 'Primary' else
                (r[0],r[1],r[3]) == ('Dry','1','levels'))]
        assert len(part) == (13 if group == 'Primary' else 260)
        print(group,len(part))
        for col,label in ((4,'set'),(5,'hull'),(8,'reason'),(14,'control')):
            print(label,*['%s=%s'%pair for pair in sorted(Counter(r[col] for r in part).items())])
        for j,label in enumerate(('R','control','excess')):
            items = []
            for row in part:
                a,b,c,d = map(int,row[10:14])
                l,h = ((a,b),(c,d),(c-b,d-a))[j]
                items.append((l,h))
            lo,hi = [max(col) for col in zip(*items,strict=True)]
            print('max',label,lo,hi,format((lo+hi)/(2*S),'.9e'))
        if group != 'Primary':
            bounds = pieces(group)[1]
            print('smallest dot lower bound',min(bounds.values()),
                  'scaled',format(min(bounds.values())/(S*S*len(POINTS)),'.9e'))


if __name__ == '__main__':
    summary((HERE/'continuation.txt').read_text().splitlines())
