"""Tie the proof's displayed numbers to the two machine-readable reports."""
from pathlib import Path
from decimal import Decimal as D

def read(name):
    return Path(__file__).with_name(name).read_text()

assert __debug__
text=read('NormalFieldProof.md')
local=read('normal-field-proof.txt').splitlines()[1:]
edges=read('normal-field-boundary.txt').splitlines()[1:]
assert len(local)==4 and len(edges)==2
for tag,label in [('reference','Analytic target'),('neural','Archived network')]:
    _,_,x,y,c,sign=next(row.split() for row in local if row.startswith(tag+' square '))
    assert sign=='positive' and c.replace(',',', ') in text
    for ab in (x,y):
        l,r=map(D,ab[1:-1].split(','))
        assert D('-1.5')<l<=r<D('1.5')
    _,integral,clips,d,a=next(row.split() for row in edges if row.startswith(tag+' '))
    assert clips=='0'
    lo,hi=map(D,integral[1:-1].split(','))
    assert 0<lo<hi and abs(D(d)-8*lo)<D('8e-12')
    assert f'| {label} | [{lo}, {hi}] | {d} | {a} |' in text
    rounded=D(a).quantize(D('0.000001'),rounding='ROUND_DOWN')
    assert text.count(str(rounded))==2
    assert rounded**2*(1+D('.21')**2)*(1+(D('.21')+8*lo)**2)<(8*lo)**2
for phrase in ['1/4096','512 panels','1/41!','160 fractional bits','half-width 2⁻²⁴',
               'h²/8','unit UV chart','maximum length','binary64','single-valued']:
    assert phrase in text
