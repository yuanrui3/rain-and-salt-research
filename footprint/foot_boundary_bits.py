"""Round binary64 roughness outputs once, before taking contrast."""
from foot_boundary import endpoint,HERE,sha256,np
from replay import evaluate,NET,UV

PLAN='19718d10f3a65b100989a8ba3978f5e4ee86f5f7a1be7f09b595515c1418ca84'

def code(ratio,L):
    a,b=ratio
    assert 0<=a<=b
    k,r=divmod(a*L,b)
    return k+int(2*r>b or (2*r==b and k%2)),int(2*r==b)

def frames(seed):
    out=[]
    for t in (11,12):
        a,b=[endpoint(t,4,True,f)[3] for f in (False,True)]
        keep=(a>0)&(b>0)
        active=(a!=b)&keep
        p,q=[evaluate(UV,z,seed,z>0,NET)[:,3] for z in (a,b)]
        assert np.all(p[a==b]==q[a==b])
        out.append((keep,active,p,q))
    return out

def study():
    reference={int(row[0]):int(row[4]) for row in map(str.split,
               (HERE/'foot-boundary-phase.txt').read_text().splitlines()[1:]) if row[1]=='rough'}
    cases=[]
    for seed in range(201):
        (old,x,p,q),(keep,y,r,s)=frames(seed)
        assert old.sum()==110 and keep.sum()==56 and x.sum()==41 and y.sum()==24
        assert np.array_equal(x&keep,y) and not (keep&~old).any()
        def pairs(a,b,mask):
            return [(float(u).as_integer_ratio(),float(v).as_integer_ratio()) for u,v in zip(a[mask],b[mask],strict=True)]
        cases.append((pairs(p,q,y),pairs(p,q,x&~keep),pairs(r,s,y)))
    for bits in range(4,17):
        L=2**bits-1
        rows=[]
        ties=0
        for seed,case in enumerate(cases):
            diffs=[]
            for group in case:
                values=[]
                for a,b in group:
                    i,m=code(a,L)
                    j,n=code(b,L)
                    ties+=m+n
                    values.append(abs(i-j))
                diffs.append(values)
            earlier,lost,later=diffs
            obs=110*sum(later)-56*(sum(earlier)+sum(lost))
            fixed=sum(later)-sum(earlier)
            up=sum(a<b for a,b in zip(earlier,later,strict=True))
            rows.append((obs,fixed,up,reference[seed]))
        yield bits,rows,ties

def main():
    assert __debug__ and sha256((HERE/'BoundaryBitsPlan.md').read_bytes()).hexdigest()==PLAN
    print('bits obs_nonpos fixed_pos fixed_zero reversed reversed_no_up new_up hidden_up ref_obs_num ref_fixed_num ref_up active_ties')
    for bits,rows,ties in study():
        sums=tuple(sum(col) for col in zip(*[(a<=0,b>0,b==0,a>0>b,a>0>b and c==0,
                              c>0==d,c==0<d) for a,b,c,d in rows]))
        print(bits,*sums,*rows[100][:3],ties)

if __name__=='__main__':
    main()
