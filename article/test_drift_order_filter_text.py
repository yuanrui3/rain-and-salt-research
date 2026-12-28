"""Verify both storage tables, reference direction changes and caveats."""
from collections import defaultdict
from pathlib import Path
from itertools import product

root = Path(__file__).resolve().parent
cells = defaultdict(dict)
docs = {}
for name,count in [('filter',20),('level',16)]:
    doc = (root/('DriftOrder'+name.title()+'.md')).read_text()
    docs[name] = doc
    rows = (root/('drift-order-'+name+'.txt')).read_text().splitlines()[1:]
    assert len(rows)==count*33
    keys = set()
    for line in rows:
        k,h,g,b,p,orig,target,out,lost,new,v,d = line.split()
        key = int(h),g,int(b),p
        assert new=='0' and int(k) not in cells[key]
        cells[key][int(k)] = (orig,target,out,int(lost),float(v),float(d))
        keys.add(key)
    assert len(keys)==count
    for key in keys:
        rows = cells[key]
        assert set(rows)==set(range(33))
        z = rows[0]
        others = [rows[j] for j in range(1,33)]
        assert sum(a!=b for a,b,*_ in others)=={2:1,4:7}[key[0]]
        assert z[:2]==('H','H')
        assert (z[2]=='L')==(key==(4,'power',12,'direct')) and z[2]!='T'
        changed = sum(r[1]!=r[2] for r in others)
        fields = [*map(str,key),str(changed),str(z[3]),str(sum(r[3] for r in others))]
        fields += [f'{max(r[j] for r in others):.3e}' for j in (4,5)]
        fields += [f'{v:.3e}' for v in z[4:]]
        assert '| '+' | '.join(fields)+' |' in doc,fields
assert '1.303 × 10⁻⁶ to 1.088 × 10⁻²' in docs['filter']
assert '31.25%' in docs['level'] and '120 bits' in docs['level'] and '160 at 16' in docs['level']
for h,b in product([2,4],[12,16]):
    def values(g,p):
        return [cells[h,g,b,p][k] for k in range(1,33)]
    def maximum(g,p,j):
        return max(row[j] for row in values(g,p))
    assert sum(r[3] for r in values('power','codes'))<sum(r[3] for r in values('linear','codes'))
    assert maximum('power','codes',4)>maximum('linear','codes',4)
    for j,p in product([4,5],['direct','rebuilt']):
        assert maximum('power',p,j)<maximum('power','codes',j)
    if b==16:
        assert all(r[1]==r[2] and r[3]==0 for r in values('power','rebuilt'))
assert sum(r[1]!=r[2] for r in cells[2,'power',16,'direct'].values())==1
