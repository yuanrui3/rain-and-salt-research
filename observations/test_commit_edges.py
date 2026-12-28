"""Check the change table from independently replayed binary paths."""
from commit_edges import changes,joint,counts,report,BAND,PLAN,sha256,HERE
from test_commit import truth,e,np,close,StringIO,redirect_stdout
from itertools import product
from math import fsum

assert __debug__ and sha256((HERE/'CommitEdgesPlan.md').read_bytes()).hexdigest()==PLAN
# Additive cost. A strict improvement in the first coordinate requires a negative sign.
toy=np.array([[m.bit_count()]*4 for m in range(256)],float)
for k in range(8):
    ids,d=changes(toy,k)
    assert len(set(ids))==128 and (d==1).all() and not joint(d).any()
toy[3]=0.5
assert joint(changes(toy,0)[1]).sum()==1 and counts(changes(toy,0)[1][:,0])==(1,0,127)
assert (toy[1:]>toy[0]).all()
assert counts(np.array([-BAND,0,BAND]))==(0,3,0)

with redirect_stdout(StringIO()) as buf:
    report(truth,e)
# Compare printed values numerically to allow for the alternative UV reduction order.
raw=(HERE/'commit-edges.txt').read_text().splitlines()
for a,b in zip(buf.getvalue().splitlines(),raw,strict=True):
    if a.startswith('group') or 'joint' in a:
        assert a==b
    else:
        assert a.split()[:6]==b.split()[:6]
        close(list(map(float,a.split()[6:])),list(map(float,b.split()[6:])),2e-12)
lines=iter(raw[1:])
earlier=(HERE/'commit.txt').read_text().splitlines()
keys=('ice10','ice2','rough','normal')
def classify(seq):
    neg=sum(v< -1e-9 for v in seq)
    pos=sum(v>1e-9 for v in seq)
    return [neg,len(seq)-neg-pos,pos]

for label in ('64','128','pooled'):
    use=[i for i,x in enumerate(e[::2,2]) if label=='pooled' or x==int(label)*60]
    avg=[[fsum(q[i,c] for i in use)/len(use) for c in range(4)] for q in truth]
    monotone=[True]*4
    hits=[]
    paths=[]
    for j in range(9):
        if j<8:
            pairs=[]
            for bits in product('01',repeat=7):
                index=lambda v:int(''.join(bits[:j]+(v,)+bits[j:])[::-1],2)
                pairs.append((index('0'),index('1')))
            paths+=pairs
        else:
            pairs=[(0,k) for k in range(1,256)]
        good=[b for a,b in pairs if all(avg[b][c]<avg[a][c]-1e-9 for c in [0,2,3])]
        if j<8:
            hits.extend(sum(int(bit) for bit in f'{b:08b}'[:7-j]) for b in good)
        for c,key in enumerate(keys):
            row=next(lines).split()
            assert row[:3]==[label,str(j+1) if j<8 else 'nonempty',key]
            diffs=[avg[b][c]-avg[a][c] for a,b in pairs]
            assert list(map(int,row[3:6]))==classify(diffs)
            close(list(map(float,row[6:])),[min(diffs),max(diffs)])
            if j==7:
                first,=[line.split() for line in earlier if line.startswith(label+' ') and line.split()[2]==key]
                assert row[3:6]==first[13:16]
                close(list(map(float,first[16:])),[min(diffs),max(diffs)])
            if j<8:
                monotone[c]&=min(diffs)>1e-9
            elif monotone[c]:
                assert min(diffs)>1e-9
    assert len(set(paths))==1024
    line=next(lines).split()
    assert line[:5]==[label,'joint','masks','edges','minimum_future'] and line[5:]==[str(len(good)),str(len(hits)),str(min(hits,default='-'))]
assert next(lines,None) is None
