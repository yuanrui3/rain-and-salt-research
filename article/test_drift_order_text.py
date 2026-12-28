"""Check the boundary between mathematical statements and measured counts."""
from pathlib import Path
from itertools import product

here = Path(__file__).resolve().parent
short = (here/'ShortPaper.md').read_text()
guide = (here/'Evidence.md').read_text()
math = (here/'DriftOrder.md').read_text()
storage = (here/'DriftOrderStorage.md').read_text()
data = [r.split() for r in (here/'drift-order.txt').read_text().splitlines()[1:]]
assert len(data)==8
for mode,label in [('reference','Analytic'),('neural','Neural')]:
    for name in ('normal','roughness'):
        row = [r for r in data if r[:2]==[mode,name]]
        assert [r[2] for r in row]==['B','C']
        assert all(r[3]=='11772' and r[5]=='0' for r in row)
        a,b = (int(r[6]) for r in row)
        assert f'| {label} | {name.title()} | {a:,} | {b:,} |' in math
special, = [r for r in data if r[:3]==['neural','normal','C']]
assert special[6]=='51' and special[10:12]==['43','0']
assert f'{float(special[9])*1e6:.3f} × 10⁻⁶' in math
assert '51 of 11,772 neural comparisons' in short and 'none of the analytic comparisons' in short
records = (here/'drift-order-storage.txt').read_text().splitlines()[1:]
assert len(records)==24
for line in records:
    mode,bits,channel,choice,eps,n,*values = line.split()
    counts = dict(zip(product('ATR',repeat=2),map(int,values),strict=True))
    if bits=='32':
        assert all(i==j or v==0 for (i,j),v in counts.items())
    elif choice=='C' and channel!='roughness':
        label = 'Neural' if mode=='neural' else 'Analytic'
        suffix = ' then normalize' if channel=='renormalized' else ''
        kept = counts['R','R']
        gained = counts['A','R']+counts['T','R']
        lost = counts['R','A']+counts['R','T']
        assert f'| {label}, binary16{suffix} | {kept} | {gained} | {lost} |' in storage
        if mode=='neural' and suffix:
            assert (kept,gained,lost,int(n))==(44,11,7,2455)
            assert '44 of those 51 remained and 11 new cases appeared' in short
for text in (short,guide):
    assert '(DriftOrder.md)' in text and '(DriftOrderStorage.md)' in text
assert 'freely varying states' in short and 'previously inspected' in short
assert 'None establishes what a player can see.' in guide
assert 'four times' in short and 'Twice the last projection' in short
