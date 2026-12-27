"""Compare branch minima, recorded maxima and the local index summary."""
from pathlib import Path
from patch_local import fixture,load_model,branch,bounds,decode

here = Path(__file__).resolve().parent
rows = [s.split() for s in (here/'patch-local.txt').read_text().splitlines()]
assert len(rows)==86
text = (here/'PatchLocal.md').read_text()
z,_,events = fixture(load_model())
results = [branch(q,e) for q,e in zip(z,events['cold'])]
for scheme in (0,1):
    summaries = {}
    firsts = []
    for kind,a,i,*rest in rows:
        if int(a)!=scheme:
            continue
        i = int(i)
        if kind=='summary':
            vals = [record[scheme,i] for _,record in results]
            expected = [v for j in (0,2) for v in (sum(x[j] for x in vals),sum(x[j+1]!=0 for x in vals),max(x[j+1] for x in vals))]
            assert list(map(int,rest))==expected
            summaries[i] = expected
        else:
            assert kind=='family' and i==len(firsts)
            n,data = results[i]
            firsts.append([next((str(b) for b in range(17) if data[scheme,b,j]<=tol),'-') for j in (1,3) for tol in (0,1)])
            assert rest==[str(n),*firsts[-1]]
    assert len(firsts)==26 and len(summaries)==17
    first = min(b for b,s in summaries.items() if max(s[2],s[5])<=1)
    if not scheme:
        assert first==5 and all(s[0]==s[3]==0 for s in summaries.values())
        assert min(b for b,s in summaries.items() if s[2]==0)==15
        assert min(b for b,s in summaries.items() if s[5]==0)==14
        assert (summaries[9][4],summaries[10][4])==(7,9)
    else:
        assert first==7 and summaries[7][0]==15
assert 'five auxiliary bits' in text and 'seven bits' in text
assert f'{64+8+5} bits' in text and f'{64+24+5} bits' in text
for h,f in [(1,1),(-1.,255)]:
    try:
        bounds(h,f)
    except ValueError:
        continue
    raise AssertionError('empty range accepted')
for v in [-1,32,0.5]:
    try:
        decode(v,5,0,65535)
    except ValueError:
        continue
    raise AssertionError('invalid word accepted')
