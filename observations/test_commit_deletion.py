"""Independent retained-subset check on the binary-tree replay."""
from itertools import combinations
from math import fsum
from contextlib import redirect_stdout
from io import StringIO
from commit_deletion import report,summarize,witness,HERE,PLAN,sha256
from test_commit import truth,e,np,close

assert __debug__ and sha256((HERE/'CommitDeletionPlan.md').read_bytes()).hexdigest()==PLAN
for x in [np.array([[1.,1.,1.,1.],[1.,0.,-1.,1.]]),
          np.array([[0.,0.,1.,1.]]),np.array([[.2,.3,.5,.6]])]:
    order,means,_=summarize(x)
    for i,row in enumerate(x):
        for k in range(4):
            close(means[i,k],min(fsum(group)/(4-k) for group in combinations(row,4-k)))
    for neg in (False,True):
        ks=[k for k in range(4) if (means[:,k].min()< -1e-9 if neg else means[:,k].min()<=1e-9)]
        found=witness(means,neg)
        assert (found is None and not ks) or found[1]==ks[0]

with redirect_stdout(StringIO()) as b:
    report(truth,e)
archive=(HERE/'commit-deletion.txt').read_text().splitlines()
for s,t in zip(archive,b.getvalue().splitlines(),strict=True):
    left,right=s.split(),t.split()
    for x,y in zip(left,right,strict=True):
        if '.' in x:
            close(float(x),float(y),2e-12)
        else:
            assert x==y
records=iter(archive)
for group in ('64','128','pooled'):
    pos=[i for i in range(56) if group=='pooled' or e[2*i,2]==60*int(group)]
    n=len(pos)
    for channel in ('ice10','ice2'):
        y=truth[:,pos,int(channel=='ice2')]
        key=[(j+1,mask) for j in range(8) for mask in range(256) if not mask&(2**j)]
        differences=np.stack([y[m+2**(j-1)]-y[m] for j,m in key])
        one=np.stack([np.delete(differences,i,axis=1).mean(1) for i in range(n)])
        line=next(records).split()
        assert line[:3]==[group,channel,'single']
        assert list(map(int,line[3:7]))==[int((one< -1e-9).sum()),int((abs(one)<=1e-9).sum()),
                                         int((one>1e-9).sum()),int((one<=1e-9).any(0).sum())]
        close(float(line[7]),one.min())
        # Independent order statistics using the k smallest retained values.
        for tag in ('break','negative'):
            line=next(records).split()
            assert line[:3]==[group,channel,tag]
            k,j,m=map(int,line[3:6])
            prior=None
            for r in range(n,n-k-1,-1):
                kept=np.partition(differences,r-1,axis=1)[:,:r]
                lower=kept.mean(1)
                if r>n-k:
                    assert lower.min()>1e-9
                    prior=lower.min()
            assert lower.min()< -1e-9
            pick=int(np.flatnonzero(lower<=lower.min()+1e-14)[0])
            assert key[pick]==(j,m)
            dropped=list(map(int,line[-1].split(',')))
            assert len(set(dropped))==k and set(dropped)<=set(pos)
            ordered=sorted(zip(differences[pick],pos),key=lambda z:(-z[0],z[1]))
            assert sorted(i for v,i in ordered[:k])==dropped
            retain=[i for i in pos if i not in dropped]
            def avg(mask):
                return fsum(truth[mask,retain,int(channel=='ice2')])/len(retain)
            direct=avg(m+2**(j-1))-avg(m)
            close([prior,direct],list(map(float,line[6:8])))
            close(direct,lower.min())
assert next(records,None) is None
