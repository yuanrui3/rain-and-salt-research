from fractions import Fraction as Q
from search_weights import recover
from query_cost import summarize,pool

for b in (1,4,8):
    s = 2**b-1
    counts = []
    for m in (-2,-3,-4):
        rows = []
        for n in [0,1,s+1,2,s+1]:
            def sample(x,keys):
                if keys is None:
                    keys = range(n+1)
                if n==2:
                    return [i==n or x<=Q(1+2*s*i,2*(s+1)) for i in keys]
                return [i==n or x<=Q(2*i+1,2*(s+1)) for i in keys]
            codes,loads = recover(Q(0),Q(1),b,sample)
            assert len(codes)==n
            rows.append((n,loads))
        summary = summarize(m,b,rows)
        assert summary.maximum==s and summary.witness==(m,1 if b==1 else 2)
        counts.append(summary)
    total = pool(counts)
    assert total.witness==counts[0].witness
    charges = total.charges(b)
    assert charges['endpoints']==30 and charges['full']==12*s
    assert charges['individual']==3*b*(2*s+5)
    assert charges['shared']==3*(b+2*s+(2*b-1))
    silent = summarize(-2,b,[(0,{}),(0,{})])
    assert silent.charges(b)==dict(endpoints=4,individual=0,shared=0,full=0)
for invalid in [[],[(0,{1:1})],[(1,{})],[(722,{})],[(2,{1:1,2:1})]]:
    try:
        summarize(-3,1,invalid)
    except ValueError:
        pass
    else:
        raise AssertionError('Invalid charges accepted')
print('PASS shared, individual, exhaustive and endpoint costs, silent records and tied maxima')
