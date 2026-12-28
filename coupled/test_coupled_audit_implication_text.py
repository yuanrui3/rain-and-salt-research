"""Check claims and displayed scores against the archived reports."""
from pathlib import Path

HERE=Path(__file__).resolve().parent
def article(name):
    return (HERE/('CoupledAudit'+name.title()+'.md')).read_text()

def report(name):
    return [r.split() for r in (HERE/('coupled-audit-'+name+'.txt')).read_text().splitlines()]

def fmt(v,k=12):
    return f'{float(v):+.{k}f}'.replace('-','−')

assert __debug__
m,c,n,d=report('uniform')
for v,row in [(m,c),(n,d)]:
    assert row[2]=='32768' and row[5:]==['0',row[3],'0']
    a,b,sa,sb,r=v[2:]
    expected=f'| {v[0][:-1]} s | {fmt(a,6)} ± {float(sa):.6f} | {fmt(b,6)} ± {float(sb):.6f} | {float(r):.4f} | {row[3]} | {row[4]} |'
    assert expected in article('uniform')
assert 'None of 32,768 balanced shuffles' in article('uniform')
assert all(r[-1]=='1' and ' | '.join(fmt(x,8) for x in r[1:3]) in article('common')
           for r in report('common')[1:])
_,values,_,_,converse=report('nesting')
for x in [fmt(values[1]),values[2],*map(fmt,converse[2:4]),'draw '+converse[1]]:
    assert x in article('nesting')
_,decimal,*bounds=report('free')
assert decimal[-1]=='1' and f'{float(decimal[1]):.6f}' in article('free')
assert fmt(decimal[2],9) in article('free')
assert all(' | '.join(map(fmt,r[1:3])) in article('free') for r in bounds)
