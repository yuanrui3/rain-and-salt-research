"""Verify published units, signs, thresholds and reference labels."""
from decimal import Decimal as D
from pathlib import Path
HERE=Path(__file__).resolve().parent

def read(name):
    return (HERE/name).read_text()

def micro(x):
    return f'{D(x)*1000:+.6f}'.replace('-','−')

def check(proj,limit):
    rows=[s.split() for s in read('reader-projection.txt').splitlines()]
    assert rows[1]==['changed_gap','early','late','pair','1','3','4']
    assert rows[2]==['preference_changes_1based','49']
    assert rows[5]==['single','0','0','ties','0','positions']
    assert rows[8]==['single','1','1','ties','0','positions','6']
    for idx,tag in [(0,'All 164'),(3,'Pair 49'),(4,'Other 163')]:
        assert '| '+tag+' | '+' | '.join(map(micro,rows[idx][-3:]))+' |' in proj
    assert rows[6][:3]==['replace','0','changed'] and rows[7][:3]==['replace','0','same']
    assert micro(rows[6][3])+' µm' in proj and micro(rows[7][3])+' µm' in proj
    assert rows[-4]==['band','1'] and rows[-2]==['zero','1']
    for x in rows[-3][1:]+rows[-1][1:]:
        assert f'{D(x):.6f}' in proj
    for phrase in ('**pair 6**','pair 49','one early and three late','four pairs','all 164 pairs'):
        assert phrase in proj
    tbl=[s.split() for s in read('reader-limit.txt').splitlines()]
    for row,name in zip(tbl[1:4],('Uncorrected','Lower weight','Higher weight'),strict=True):
        _,a,b,c=row
        assert f'| {name} | {D(a)*1000:.6f} | {D(b)*10**6:.3f} | {D(c)*10**6:.3f} |' in limit
    assert 'by '+micro(tbl[4][1])[1:]+' µm' in limit and D(tbl[4][1])<0
    for i,dt in [(5,10),(8,2)]:
        assert tbl[i][-3:]==(['2','2','0'] if dt==10 else ['1','1','0'])
        assert tbl[i+1][-3:]==(['1','0','0'] if dt==10 else ['0','0','0'])
        a,b,c,d=map(micro,tbl[i+2][-4:])
        assert f'| {dt} s | [{a}, {d}] | [{b}, {c}] |' in limit
    assert tbl[-2][-1]=='79' and tbl[-1][-1]=='52'
    for phrase in ('79 continuous contrasts','52 by more','after four events',
                   'We discarded those results','same','other step sizes or real ice'):
        assert phrase in limit

assert __debug__
a,b=read('ReferenceProjection.md'),read('ReferenceLimit.md')
check(a,b)
for j,x,y in [(0,'+0.000829','−0.000829'),(0,'0.482543','0.482542'),
              (1,'0.360288','0.360287'),(1,'−0.018321','−0.018320'),(1,'52 by more','51 by more')]:
    docs=[a,b]
    assert x in docs[j]
    docs[j]=docs[j].replace(x,y)
    try:
        check(*docs)
    except AssertionError:
        continue
    raise AssertionError(x)
