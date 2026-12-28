"""Check dual upper bounds and direct reversal witnesses using rational arithmetic."""
from itertools import permutations,product
from io import StringIO
from contextlib import redirect_stdout
from coupled_audit_quota import HERE,main,search,solve,stored,F,np

def exhaustive():
    choices=list(permutations(range(4)))
    rng=np.random.default_rng(218)
    for trial in range(32):
        rows=rng.integers(-4,5,(4,2,4)).tolist() if trial else [[[0]*4,[0]*4]]*4
        table=[(sum(mask),sum(rows[i][mask[i]][labels[i]] for i in range(4)))
               for mask in product((0,1),repeat=4) for labels in choices]
        for p in [F(0),F(1,3),F(2),F(10)]:
            s=solve(rows,p)
            assert s['total']-s['count']*p==max(v-k*p for k,v in table)
        last,first,calls=search(rows)
        assert calls<=256
        if last:
            k,b,_=last
            assert max(y for x,y in table if x<=k)<=b<=0
        if first:
            k,b,_=first
            assert 0<b<=max(y for x,y in table if x<=k)

def audit(block,grid):
    header,labels,prices,adjusted,feasible=[line.split() for line in block]
    mode,key,k,decimal,exact,pmark,pen,umark,unit=header
    assert pmark=='penalty' and umark=='unit'
    k=int(k)
    assert 0<=k<=128 and key in ('2s','10s','upper','witness')
    assert labels[0]=='assignment' and len(labels)==2 and prices[0]=='prices'
    idx=list(map(int,labels[1]))
    assert sorted(idx)==sorted(list(range(4))*32)
    def mask(row,name):
        assert row[0]==name
        switches=list(map(int,row[1:]))
        assert sorted(set(switches))==switches and set(switches)<=set(range(128))
        return set(switches)
    opt=mask(adjusted,'adjusted')
    pick=mask(feasible,'feasible')
    assert len(pick)<=k
    p=F(pen)
    unit=int(unit)
    assert p>=0 and unit==max(F(float(x)).denominator for x in grid.flat)
    price=[F(-int(x),unit*(p*unit).denominator) for x in prices[1:]]
    assert len(price)==4
    fixed=key in ('2s','10s')
    if fixed:
        assert k==p==0 and not opt and not pick
    def val(i,j,t):
        return F(float(grid[i,int(key=='10s') if fixed else int(t),j]))
    dual=32*sum(price)
    actual=primal=0
    for i,j in enumerate(idx):
        upper=max(val(i,h,t)-t*p-price[h] for h in range(4) for t in (0,1))
        here=val(i,j,i in opt)-p*(i in opt)
        assert upper+price[j]==here
        primal+=here
        dual+=upper
        actual+=val(i,j,i in pick)
    assert primal==dual and actual<=dual+p*k
    final=actual if key=='witness' else dual+p*k
    assert final/128==F(exact) and f'{float(final/128):.12f}'==decimal
    if key=='upper':
        assert final/128 < -F(1,10**12)
    if key=='witness':
        assert len(pick)==k and final/128 > F(1,10**12)
    return mode,key,k

assert __debug__
exhaustive()
with redirect_stdout(StringIO()) as buf:
    main()
assert buf.getvalue()==(HERE/'coupled-audit-quota.txt').read_text()
lines=iter(buf.getvalue().splitlines())
inputs=stored(512)
for mode in ('reference','neural'):
    counts={}
    for key in ('2s','10s','upper','witness'):
        if key=='upper':
            label,term,calls=next(lines).split()
            assert label==mode and term=='calls' and int(calls)<=256
        block=[next(lines) for _ in range(5)]
        m,l,k=audit(block,inputs[mode])
        assert (m,l)==(mode,key)
        counts[key]=k
        for i in (1,2):
            bogus=block.copy()
            row=bogus[i].split()
            row[1]='0'*128 if i==1 else str(int(row[1])+10**24)
            bogus[i]=' '.join(row)
            try:
                audit(bogus,inputs[mode])
            except AssertionError:
                pass
            else:
                raise AssertionError('invalid assignment or dual price accepted')
    assert counts['upper']+1==counts['witness']
    line,=[r for r in (HERE/'coupled-audit-switch.txt').read_text().splitlines()
           if r.startswith('test '+mode+' some ')]
    assert int(line.split()[3])<=counts['witness']
assert next(lines,None) is None
