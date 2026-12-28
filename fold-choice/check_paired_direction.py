"""Independent integer signs and set intersections on existing text logs."""
if not __debug__:
    raise SystemExit('Enable assertions')
from pathlib import Path
from hashlib import sha256
from collections import Counter

here=Path(__file__).resolve().parent
base=here
def source(name,digest):
    data=(base/name).read_bytes()
    assert sha256(data).hexdigest()==digest
    return [r.split() for r in data.decode().splitlines()]

def audit():
    assert __debug__
    rows=source('feature-draw.txt','fe222e886b2fa8cb8e0f4ba41832a3afe3e4559057b1592f6c64e5dca23ba07e')
    omitted=source('feature-omit.txt','9a3e33538bdbe6d59a2da34ecc8164c89f7456231c456f17aab11ebeb6b1dba3')
    tab=[r.split() for r in (here/'paired-direction.txt').read_text().splitlines()]
    assert len(tab)==18
    assert tab[0]==['byte','/','continuous','rise','fall','mixed','tie']
    keys=set(range(64))
    def idx(r):
        return 4*(int(r[0])-18024)+int(r[1])
    def ticks(s):
        assert len(s.split('.')[1])==12
        return int(s.replace('.',''))
    data={idx(r):list(map(ticks,r[2:])) for r in rows if r[0].isdigit()}
    assert data.keys()==keys
    assert all(a[0]<-1001 and abs(a[7]-a[6]-a[5])<=1 for a in data.values())
    assert all(abs(q)>1001 for a in data.values() for q in a[:6])
    lower={n for n,v in data.items() if v[7]-v[6]<-1000}
    assert len(lower)==60
    groups={}
    veto={}
    for p,c in [('byte',1),('continuous',3)]:
        u={n for n,row in data.items() if row[c]>1000}
        v={n for n,row in data.items() if row[c+1]>1000}
        groups[p]={'rise':u&v,'fall':keys-(u|v),'mixed':u^v,'tie':set()}
        veto[p]={idx(r) for r in omitted if r[0].isdigit() and
                 (r[2].startswith(p+'_') or r[2]=='ice') and (r[4]!='-' or r[5]!='-')}
    assert [len(veto[p]) for p in ('byte','continuous')]==[20,29]
    for row in tab[1:5]:
        assert list(map(int,row[1:]))==[len(groups['byte'][row[0]] & groups['continuous'][j]) for j in tab[0][3:]]
    stable={}
    for direction in ('rise','fall'):
        for label,precisions in [('byte',['byte']),('continuous',['continuous']),('both',['byte','continuous'])]:
            common=set.intersection(*(groups[p][direction] for p in precisions))
            survive=common-set.union(*(veto[p] for p in precisions))
            for status,group in [('full',common),('stable',survive)]:
                view,=[r[3:] for r in tab if r[:3]==[direction,label,status]]
                parts=[len(group&set(range(j,64,4))) for j in range(4)]
                sizes=Counter(sum(n//4==d for n in group) for d in range(16))
                assert list(map(int,view))==[len(group),len(lower&group),*parts,*[sizes[j] for j in range(5)]]
            if label=='both':
                stable[direction]=survive
                print(direction,'stable (draw,partition)',[(18024+n//4,n%4) for n in sorted(survive)])
    assert stable['rise'].isdisjoint(stable['fall'])
    print('PASS all table entries, original archive identities and error column')

if __name__=='__main__':
    audit()
