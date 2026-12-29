"""Independent half-last-place units for published frozen idle columns."""
from fractions import Fraction as F
import io,contextlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
buf=io.StringIO()
with contextlib.redirect_stdout(buf):
    import movement
# A and B are path lengths approaching and moving away in 1/200000 units.
# A+B in 2*d +/-1, B-A in 2*(after-before) +/-2.
for line,row in zip(buf.getvalue().splitlines(),[
        ('test','coarse',1547,9031,10579),('test','stream',1547,7693,7471),
        ('longer','coarse',847,5817,6665),('longer','stream',847,6640,6547)]):
    group,model,d,before,after=row
    g,m,_,l,h=line.split()[:5]
    assert (g,m)==(group,model)
    # Feasible boundary intersections for this two-dimensional polygon.
    ratios=[]
    for length in (2*d-1,2*d+1):
        for difference in (2*(after-before)-2,2*(after-before)+2):
            a=F(length-difference,2)
            b=length-a
            if min(a,b)>=0:ratios.append(a/(a+b))
        if abs(length-2*(after-before))<=2:ratios.append(F(0))
        if abs(-length-2*(after-before))<=2:ratios.append(F(1))
    assert (min(ratios),max(ratios))==(F(l),F(h))
assert len(buf.getvalue().splitlines())==4
print('four envelopes agree')
from math import floor,ceil
for line in buf.getvalue().splitlines():
    g,m,_,l,h=line.split()[:5]
    label={'test':'Ordinary','longer':'Longer events'}[g]
    row,=[r for r in Path(__file__).with_name('Movement.md').read_text().splitlines()
          if r.startswith('| '+label+' |') and r.count('|')==5]
    cells=[s.strip() for s in row.split('|')]
    assert cells[2]=={'test':'0.01547','longer':'0.00847'}[g]
    if m=='coarse':
        assert F(l)==0 and cells[3]==f'0 to {ceil(F(h)*100000)/1000:.3f}%'
    else:
        assert cells[4]==f'{floor(F(l)*10000)/100:.2f} to {ceil(F(h)*10000)/100:.2f}%'
print('all four outward percentage intervals agree')
