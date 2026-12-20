"""Validate and format the two targets from the archived intensity errors."""
from decimal import Decimal as D
from pathlib import Path


def report(data):
    header,*rows = data.splitlines()
    assert header=='material seconds endpoint camera temporal twice_product'
    assert len(rows)==8
    table = ['| Material | Duration (s) | Closing time | Matching exposure | Temporal change | Cross term |',
             '|---|---:|---:|---:|---:|---:|']
    outcomes = []
    for m,(tag,name) in enumerate((('reference','Analytic'),('neural','Neural'))):
        scores = []
        for i,h in enumerate((0,90,120)):
            mode,stamp,*values = rows[4*m+i].split()
            assert (mode,stamp)==(tag,str(h))
            a,b,c,p = map(D,values)
            assert min(a,b,c)>=0 and abs(a*a-b*b-c*c-p)<=D('1e-14')
            assert abs(p)<=2*b*c+D('1e-14')
            if h==0:
                assert a==b and c==p==0
            scores.append((a,b))
            table.append(f'| {name} | {h} | {1000*a:.5f} | {1000*b:.5f} | {1000*c:.5f} | {1000000*p:.7f} |')
        def direction(x):
            return 'tie' if abs(x)<=D('1e-10') else 'lower' if x<0 else 'higher'
        ds = [direction(x-y) for x,y in zip(scores[2],scores[1])]
        status = 'reversal' if sorted(ds)==['higher','lower'] else 'no_reversal'
        assert rows[4*m+3].split()==[tag,'120_vs_90',*ds,status]
        outcomes.append(f'{name} · closing time {ds[0]} · matching exposure {ds[1]}')
    return '\n'.join(table+['',*outcomes])


if __name__=='__main__':
    root = Path(__file__).parent
    result = report((root/'trailing.txt').read_text())
    assert result in (root/'TrailingResults.md').read_text()
    print('PASS six intensity comparisons, paired rankings and displayed values')
