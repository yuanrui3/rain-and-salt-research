"""Maximize a one-dimensional lower bound over unrestricted common labels."""
from coupled_audit_nesting import F,exact,HERE,sha256,mean
from itertools import combinations

PLAN='5370b4270b1aa201384210bb048b4915e95ff52dacae3b8b0998001126e3b209'

def search(a,b):
    scale=max(v.denominator for matrix in (a,b) for row in matrix for v in row)
    assert all(scale%x.denominator==0 for m in (a,b) for row in m for x in row)
    u,v=[[[int(z*scale) for z in row] for row in m] for m in (a,b)]
    candidates={F(0),F(2)}
    for r,s in zip(u,v,strict=True):
        for i,j in combinations(range(len(r)),2):
            if s[i]!=s[j]:
                w=F(r[i]-r[j],s[i]-s[j])
                if 0<w<2:
                    candidates.add(w)
    def bound(w):
        p,q=w.numerator,w.denominator
        return F(sum(min(x*q-y*p for x,y in zip(r,s,strict=True))
                     for r,s in zip(u,v,strict=True)),len(a)*q*scale)
    value,w=max((bound(w),w) for w in candidates)
    def pick(direction):
        return [min(range(len(r)),key=lambda j:(r[j]-w*s[j],direction*s[j],j))
                for r,s in zip(a,b,strict=True)]
    return len(candidates),w,value,pick(1),pick(-1)

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditFreePlan.md').read_bytes()).hexdigest()==PLAN
    a,b=exact()
    n,w,value,low,high=search(a,b)
    print('candidates',n,'lambda',w,'bound',value)
    print('decimal',f'{float(w):.12f}',f'{float(value):.12f}','proved',int(value>(1+w)*F(1,10**12)))
    for key,idx in [('minN',low),('maxN',high)]:
        print(key,*(f'{float(mean(m,idx)):.12f}' for m in (a,b)),''.join(map(str,idx)))

if __name__=='__main__':
    main()
