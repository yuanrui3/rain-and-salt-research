"""Cross-check numerical claims and histogram summaries without the simulator."""
from decimal import Decimal as D
from pathlib import Path


def check(text,paper,guide):
    rows = [[cell.strip() for cell in line.split('|')[1:-1]]
            for line in text.splitlines() if line.startswith('| ')]
    bins = [row for row in rows if row[0].isdigit()]
    assert [int(row[0]) for row in bins]==list(range(len(bins)))
    def get(name):
        row, = [row for row in rows if row[0]==name]
        return row
    for col,kind in enumerate(('Raw','Grouped'),1):
        hist = [D(row[col]) for row in bins]
        _,average,changed,maximum,interval = get(kind)
        assert all(v>=0 for v in hist) and abs(sum(hist)-1)<=len(hist)*D('5e-13')
        assert abs(sum(i*v for i,v in enumerate(hist))-D(average))<=(1+sum(range(len(hist))))*D('5e-13')
        assert abs(1-hist[0]-D(changed))<=D('1e-12')
        assert int(maximum)==max(i for i,v in enumerate(hist) if v)
        a,b = map(D,interval[1:-1].split(','))
        assert 0<=a<b<=1
    assert int(maximum)==8 and 'eight grouped observations out of 721' in paper
    assert f'mean was only {D(average):.3f}' in paper
    assert all(f'{100*hist[0]:.2f}%' in doc for doc in (guide,paper))
    n,r = get('Normal chord'),get('Roughness')
    assert n[3]==r[3] and n[4]!=r[4] and f'{int(n[3]):,} seconds' in paper
    assert f'{D(n[1]):.6f} and {D(r[1]):.6f}' in paper


if __name__=='__main__':
    root = Path(__file__).resolve().parents[1]
    docs = [(root/p).read_text() for p in ('heat-replay/Results.md','PAPER.md','normal-geometry/RestartGuide.md')]
    check(*docs)
    for i,token in [(0,'0.663655589350'),(0,'0.526367493350'),(0,'0.002148342493'),
                    (1,'0.000510'),(1,'7,140 seconds'),(2,'66.37%')]:
        altered = docs.copy()
        assert token in altered[i]
        altered[i] = altered[i].replace(token,'0')
        try:
            check(*altered)
        except AssertionError:
            continue
        raise AssertionError(token)
    print('Heat histograms, means, maxima and prose matched. Six alterations rejected.')
