from pathlib import Path
base=Path(__file__).resolve().parent
def read(name):
    return (base/name).read_text()
def data(name):
    return [l.split() for l in read(name+'.txt').splitlines()[1:]]

assert data('linkage')[-1][:5]==['bounds','44','78','9','prior']
assert 'At least 44 rows' in read('Linkage.md')
swap,=data('linkage-swap')
assert swap[:5]==['19','42014','44','15','61,62/85,98']
text=read('LinkageSwap.md')
assert '44 of 221' in text and '42,014' in text
for z in swap[5:8]:
    assert f'{float(z)*1e6:+.3f}' in text
normal={(int(t),name):list(map(float,values)) for t,name,k,*values in data('linkage-anchor') if k=='N'}
for t in (12,13):
    a,b=normal[t,'table'],normal[t,'neural']
    assert a[0]<b[0] and a[1]>b[1]
for t in (14,16):
    assert f"{normal[t,'neural'][1]*1e6:.3f} millionths" in read('LinkageAnchor.md')
rows=data('linkage-screen')
for z in (rows[-1][1],rows[0][-1]):
    assert f'{float(z)*1e6:.3f} millionths' in read('LinkageScreen.md')
