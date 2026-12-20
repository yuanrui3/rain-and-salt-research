"""Audit the archive without importing the simulator or original scoring rules."""
from decimal import Decimal
from itertools import product
from pathlib import Path


def change(after,before):
    diff = after-before
    if abs(diff)<=Decimal('1e-10'):
        return 'tie'
    return 'higher' if diff>0 else 'lower'


def report(text):
    lines = text.splitlines()
    assert len(lines)==174
    tokens = iter(line.split() for line in lines)
    directions = ('lower','tie','higher')
    output = [
        '| Material | Error | Closing time | Matching lower | Matching tied | Matching higher |',
        '|---|---|---|---:|---:|---:|']
    overlap = ['| Material | Both | Interaction only | Pooled only | Neither |',
               '|---|---:|---:|---:|---:|']
    for material,label in [('reference','Analytic'),('neural','Neural')]:
        pairs = []
        for k in [2,3,4,5,6,7,9,10,11,12,13,14]:
            curves = {}
            for width,target in product((0,90,120),('close','matching')):
                row = next(tokens)
                assert row[:4]==[material,str(k),str(width),target]
                entries = tuple(map(Decimal,row[4:]))
                assert len(entries)==6 and all(v.is_finite() and v>=0 for v in entries)
                interaction,pooled,*parts = entries
                assert abs(pooled**2-sum(parts))<=Decimal('1e-14')
                assert abs(interaction**2/16-parts[-1])<=Decimal('1e-14')
                curves[width,target] = entries
            assert curves[0,'close']==curves[0,'matching']
            rank = tuple(tuple(change(curves[120,t][j],curves[90,t][j])
                               for t in ('close','matching')) for j in range(2))
            assert next(tokens)==[material,str(k),'directions',*rank[0],*rank[1]]
            pairs.append(rank)
        for j,name in enumerate(('interaction','pooled')):
            flat = []
            for close in directions:
                values = [str(sum(pair[j]==(close,match) for pair in pairs)) for match in directions]
                output.append('| '+' | '.join([label,name,close,*values])+' |')
                flat.extend(values)
            assert sum(map(int,flat))==12
            assert next(tokens)==[material,name,*flat]
        yes = ('lower','higher')
        left = {k for k,p in enumerate(pairs) if p[0]==yes}
        right = {k for k,p in enumerate(pairs) if p[1]==yes}
        values = list(map(str,(len(left&right),len(left-right),len(right-left),12-len(left|right))))
        assert next(tokens)==[material,'original',*values]
        overlap.append('| '+' | '.join([label,*values])+' |')
    assert next(tokens,None) is None
    return '\n'.join(output+['',*overlap])


def example_rows(data):
    values = {}
    for line in data.splitlines():
        m,k,h,target,p,q,*_ = line.split()
        if (m,k)==('reference','10') and h in ('90','120'):
            values[h,target] = (Decimal(p),Decimal(q))
    rows = []
    for name,key in [('Closing instant','close'),('Matching exposure','matching')]:
        fields = [f'{values[h,key][i]*1000:.5f}' for i in (0,1) for h in ('90','120')]
        rows.append('| '+' | '.join([name,*fields])+' |')
    return '\n'.join(rows)


if __name__=='__main__':
    root = Path(__file__).parent
    data = (root/'window.txt').read_text()
    page = (root/'WindowResults.md').read_text()
    assert report(data) in page and example_rows(data) in page
    print('PASS every exposure score, energy identity, count and displayed ranking')
