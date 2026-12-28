"""Exact multiplicity and minimum-rate controls for continuous unit drift."""
from collections import defaultdict,Counter
from hashlib import sha256
from contact_slew import ROOT,records

PLAN = 'fc84615acaa774d98db7a33f47f5bbc6910264c3752fd3987833c51c8876ad29'
LIMITS = [0,5,10,20,40,60,80,120,None]


def minimum(y,r):
    jump = max(abs(y[t+1]-y[t]) for t in range(4,12))
    # Two readings can differ through the offset change and two residuals.
    lower = max(0,jump-min(1,2*(20-2*r))-4*r)
    b = [0]*13
    x = list(y)
    if jump==80:
        expected = max(40,79-4*r)
        for t in range(4,13):
            if y[t]==80:
                b[t] = int(r<10)
                x[t] = 80-b[t]-2*r
            else:
                x[t] = 2*r
    elif jump==20:
        expected = max(0,19-4*r)
        b[4] = int(r<5)
        x[4] = max(0,10-b[4]-2*r)
        x[5] = min(0,-10+2*r)
    else:
        assert not any(y)
        expected = 0
    assert x[0]==x[1]==0
    assert all(abs(v)<=20-2*r and abs(a-u-v)<=2*r for a,u,v in zip(y,x,b,strict=True))
    assert max(abs(a-c) for a,c in zip(b,b[1:]))<=1
    achieved = max(abs(x[i+1]-x[i]) for i in range(4,12))
    assert achieved==expected==lower
    return lower


def main():
    assert __debug__ and sha256((ROOT/'ContactRateMultiplicityPlan.md').read_bytes()).hexdigest()==PLAN
    groups = defaultdict(list)
    for name,(_,v) in records().items():
        groups[tuple(pair[0] for pair in v['signed'])].append(name)
    rows = [line.split() for line in (ROOT/'contact-rate.txt').read_text().splitlines()]
    table = {(r[2],int(r[3])):r[4:] for r in rows if r[:2]==['0','1'] and len(r)==13}
    assert len(table)==121
    counts = Counter()
    print('records minimum_K_r0_to_r10')
    for y,names in sorted(groups.items()):
        ks = [minimum(y,r) for r in range(11)]
        print(','.join(names),*ks)
        for r,k in enumerate(ks):
            seq, = {tuple(table[n,r]) for n in names}
            for limit,z in zip(LIMITS,seq,strict=True):
                assert (z=='-')==(limit is not None and limit<k)
                j = (int(len(seq[-1])>1) if z=='-' else
                     2 if len(seq[-1])==1 else 3 if len(z)==1 else 4)
                counts[limit,j]+=1
                counts[limit,j+5]+=len(names)
    print('K definite_invalid ambiguous_invalid definite_kept resolved ambiguous')
    for limit,row in zip(LIMITS,rows[495:504],strict=True):
        key = 'free' if limit is None else str(limit)
        assert row[:3]==['0','1',key]
        assert list(map(int,row[3:]))==[counts[limit,j] for j in range(5,10)]
        print(key,*(counts[limit,j] for j in range(5)))


if __name__=='__main__':
    main()
