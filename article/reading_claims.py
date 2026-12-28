"""Cross-check existing results while preserving their different units of analysis."""
from collections import Counter
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PLAN='6717cec00553903afe83117c5aece62018b798668d6c82173c9e391a0557be19'
EPS=D('1e-9')

def rows(path):
    return [s.split() for s in (ROOT/path).read_text().splitlines() if s.strip()]

def sign(v):
    return 'H' if v>EPS else 'L' if v< -EPS else 'T'

def assignment():
    table=rows('fold-choice/scores.txt')
    assert table[0]=='assignment digest channel main both difference direction'.split()
    found={}
    hashes={}
    for a,digest,k,low,high,change,flag in table[1:]:
        i=int(a)
        assert hashes.setdefault(i,digest)==digest
        assert (i,k) not in found and abs(D(high)-D(low)-D(change))<D('1e-15')
        assert sign(D(change))==flag
        found[i,k]=flag
    assert len(set(hashes.values()))==33 and len(found)==165
    def triple(i,fmt):
        return ''.join(found[i,k] for k in ['ice',fmt+'_rough',fmt+'_normal'])
    for fmt in ('byte','continuous'):
        assert triple(0,fmt)=='LHH'
        yield fmt,Counter(triple(i,fmt) for i in range(1,33))

def draws():
    data=rows('fold-choice/feature-draw.txt')
    assert data[0]=='seed partition ice byte_rough byte_normal continuous_rough continuous_normal contrast_error main_error both_error'.split()
    base,=[D(r[1]) for r in data if r[0]=='coarse']
    found={}
    for row in data[1:]:
        if not row[0].isdigit():
            continue
        key=tuple(map(int,row[:2]))
        assert key not in found and len(row)==10
        ice,r,n,rc,nc,delta,a,b=map(D,row[2:])
        assert abs(b-a-delta)<=D('1.1e-12') and min(a,b)>base+EPS
        # Check that the precision of the row cannot change the label.
        for v in (ice,r,n,rc,nc,delta):
            assert sign(v-D('5e-13'))==sign(v+D('5e-13'))
        found[key]=(''.join(map(sign,(ice,r,n))),sign(delta))
    assert set(found)=={(i,j) for i in range(18024,18040) for j in range(4)}
    assert all(t[0]=='L' for t,_ in found.values())
    return found

def physical():
    data=rows('observations/commit.txt')
    assert data[0][:7]=='minutes n metric physical final earlier all'.split()
    p,q,r=[v for v in data[1:] if v[2]=='ice10']
    assert [v[:2] for v in (p,q,r)]==[['64','32'],['128','24'],['pooled','56']]
    for j in (3,4,6):
        assert abs((32*D(p[j])+24*D(q[j]))/56-D(r[j]))<=D('1.01e-12')
    assert all(int(p[j])+int(q[j])==int(r[j]) for j in (10,11,12))
    return [D(r[j]) for j in (3,4,6)],r[10:13]

def panes(text):
    results=rows('coupled/coupled-audit-transfer.txt')
    assert results[0]==['split','quantity','original','free_min','free_max']
    for k in ('test','longer'):
        section=text.split(k+': 128 pairs, 64 points per surface, 4 fixed surfaces\n')[1]
        section=section.split('stream/neural minus coarse/neural. Negative favors first. 95% paired intervals.\n',1)[1]
        line=section.splitlines()[3]
        match=re.fullmatch(r'\s*action error\s+([+−.0-9-]+) \[([+−.0-9-]+), ([+−.0-9-]+)\]',line)
        assert match
        point,left,right=map(D,match.groups())
        assert left<0<right and left<point<right
        neural,=[D(r[2]) for r in results if r[:2]==[k,'N']]
        analytic,=[D(r[2]) for r in results if r[:2]==[k,'D']]
        assert abs(point-neural)<D('5e-8') and sign(neural)==sign(analytic)
        yield k,point,left,right,analytic

def main():
    assert __debug__ and sha256((HERE/'ReadingClaimsPlan.md').read_bytes()).hexdigest()==PLAN
    print('sweep channel joint_count')
    for mode,c in assignment():
        print('assignments',mode,*sorted(c.items()))
    grid=draws()
    print('draws byte',*sorted(Counter(t for t,_ in grid.values()).items()))
    print('draws error',*sorted(Counter(v for _,v in grid.values()).items()))
    print('draws byte LHH by partition',*(sum(t=='LHH' and k[1]==j for k,(t,v) in grid.items()) for j in range(4)))
    means,c=physical()
    print('ice10_mm physical final all',*means,'lower tied higher',*c)
    for record in panes((ROOT/'coupled/results.txt').read_text()):
        print('action neural low high analytic',*record)

if __name__=='__main__':
    main()
