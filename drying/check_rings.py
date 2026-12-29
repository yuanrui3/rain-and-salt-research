"""Check the immutable published derivative screen against the planned numerical summary."""
import contextlib,io,runpy
from pathlib import Path
from collections import Counter
assert __debug__
base=Path(__file__).resolve().parent
def run(name):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):
        runpy.run_path(str(base/name))
    return buf.getvalue().splitlines()
rows=run('rings.py')
assert len(rows)==28
counts=Counter()
sig={}
for row in rows[:-1]:
    ids,rank,s,r=row.rsplit(' ',3)
    p=int(ids.split()[0])
    n=ids.count(',')+1 if not ids.endswith(',)') else 1
    if n==1:assert rank=='113'
    if n==2:assert rank=='224'
    if n==3:
        sep=round(float(ids.split(', ')[-1][:-1])-37,3)
        assert rank==('224' if sep==.01 else '235')
        assert (float(s)>1e-8)==(sep>.01)
        sig[p,sep]=float(s),float(r)
    counts[n,rank]+=1
assert counts=={(1,'113'):3,(2,'224'):12,(3,'224'):3,(3,'235'):9}
lines=[l for l in (base/'ThreeRings.md').read_text().splitlines() if l.startswith(('| 4 |','| 16 |','| 64 |'))]
assert len(lines)==3 and len(sig)==12
for row in lines:
    _,p,s,r,w,_=[c.strip() for c in row.split('|')]
    a,b=sig[int(p),.01]
    c=sig[int(p),10][1]
    def sci(x):
        mant,exp=f'{x:.4e}'.split('e')
        return mant+' × 10'+str(int(exp)).translate(str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
    assert (s,r,w)==(sci(a),sci(b),f'{c:.5f}')
refs=run('projection.py')
assert len(refs)==18
for row in refs:
    p,d,_,_,leading,error=row.split()
    if error!='None':
        assert float(error)<1.83e-8
        # Compare every printed residual to the independent decimal projection.
        import decimal
        if 'reference' not in globals():
            with contextlib.redirect_stdout(io.StringIO()):
                reference=runpy.run_path(str(base/'projection.py'))['calc']
        exact=reference(int(p),decimal.Decimal(d),90)[0]
        assert abs(sig[int(p),float(d)][1]/float(exact)-1)<1e-6
    if float(d)<=.01:assert float(leading)<.0175*float(d)**2
    if p=='64' and d=='10':assert .649<float(leading)<.651
print('PASS all 27 ranks, 9 table values, 18 scalar checks')
