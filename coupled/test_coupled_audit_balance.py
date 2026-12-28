"""Check permutation frequencies, first witnesses and sampling moments."""
from test_coupled_audit_surface import original,data,np,permutations,HERE,F,StringIO,redirect_stdout
from coupled_audit_balance import moments,main

assert __debug__
for n in (4,8):
    rng=np.random.default_rng(n)
    x,y=rng.integers(-9,13,(2,n,4)).tolist()
    for a,b in ((x,x),(x,y),([[3]*4]*n,y)):
        def means(rows):
            return [F(sum(row[j] for row,j in zip(rows,p,strict=True)),n) for p in options]
        options=sorted(set(permutations([i%4 for i in range(n)])))
        u,v=means(a),means(b)
        m=len(options)
        assert moments(a,b)==sum(i*j for i,j in zip(u,v,strict=True))/m-sum(u)*sum(v)/m**2

with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-balance.txt').read_text()
lines=buf.getvalue().splitlines()
x,y=original(data,'longer')[0,:2]
n=len(x)
def covariance(a,b):
    r=a-a.mean(1,keepdims=True)
    s=b-b.mean(1,keepdims=True)
    same=(r*s).sum()
    distinct=r.sum(0)@s.sum(0)-same
    return (same-distinct/(n-1))/(4*n*n)

def check(row,items):
    np.testing.assert_allclose(list(map(float,row.split()[1:])),items,rtol=0,atol=1e-12)

sx,sy=[np.sqrt(covariance(z,z)) for z in (x,y)]
check(lines[4],[x.mean(),y.mean(),sx,sy,covariance(x,y)/(sx*sy)])
ids=np.arange(n)
home=ids%4
i,j=np.where(np.triu(home[:,None]!=home,1))
swap=np.tile(home,(len(i),1))
k=np.arange(len(i))
swap[k,i],swap[k,j]=home[j],home[i]
rng=np.random.default_rng(27411)
draw=np.stack([rng.permutation(home) for _ in range(32768)])
witness=iter(lines[7:])
for row,labels in [(1,swap),(2,draw)]:
    for label in range(4):
        assert np.all((labels==label).sum(1)==32)
    a,b=[z[ids,labels].mean(1) for z in (x,y)]
    assert min(abs(a).min(),abs(b).min())>1e-12
    flags=[a<0,b>0,(a<0)&(b>0),(a==0)|(b==0)]
    design='swap' if row==1 else 'draw'
    assert lines[row].split()==[design,str(len(a)),*(str(v.sum()) for v in flags)]
    for key,v in zip(('rough','normal','both','tie'),flags,strict=True):
        if v.any():
            t=np.flatnonzero(v)[0]
            pos=f'{i[t]},{j[t]}' if row==1 else str(t)
            result=next(witness).split()
            assert result[:3]==[design,key,pos] and len(result)==6
            np.testing.assert_allclose(list(map(float,result[3:5])),[a[t],b[t]],rtol=0,atol=1e-12)
            assert result[5]==''.join(map(str,labels[t]))
assert next(witness,None) is None
check(lines[5],[a.mean(),b.mean(),a.std(),b.std(),np.corrcoef(a,b)[0,1]])
