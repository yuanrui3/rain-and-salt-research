from schedule_alias import cases,FITS,HERE,sha256,F
from itertools import combinations

PLAN='8056824ac543ad65b608ca82fee184ab73cf7ccd8bc679c8a6cb286704263612'

def best(x,y):
    points={F(0),F(1)}
    for (a,b),(c,d) in zip(x,y,strict=True):
        if (a-b)*(c-d)<0:
            points.add(F(d-c,a-b+d-c))
    def score(t):
        p=t.numerator
        q=t.denominator-p
        return F(sum(min(p*a+q*c,p*b+q*d) for (a,b),(c,d) in zip(x,y)),p+q)
    return max(((score(t),t) for t in sorted(points)),key=lambda r:r[0])

def main():
    assert __debug__ and sha256((HERE/'ScheduleCrossFitPlan.md').read_bytes()).hexdigest()==PLAN
    rows=list(cases())[:4]
    unit=max(r[-1] for r in rows)
    channels={name+'_'+label:(v[:,:,j]*(unit//s)).tolist()
              for name,_,_,v,s in rows for j,label in enumerate(['r','n'],2)}
    bounds={(a,b):best(x,y) for (a,x),(b,y) in combinations(channels.items(),2)
            if a[:-2]!=b[:-2]}
    print('fits first second weight lower status ids')
    for group in [*combinations(FITS[:4],2),FITS[:4]]:
        subset={k:v for k,v in channels.items() if k[:-2] in group}
        (a,b),(val,t)=max(((k,z) for k,z in bounds.items() if set(k)<=subset.keys()),key=lambda item:item[1][0])
        gap=val/(164*unit)
        status='excluded' if gap*10**9>=-1 else 'open'
        ids='-'
        for x in subset.values():
            bits=[int(j<i) for i,j in x]
            if all(sum(r[i] for i,r in zip(bits,y))*10**9 < -164*unit for y in subset.values()):
                assert status!='excluded'
                status='witness'
                ids=','.join(str(i) for i,k in enumerate(bits) if k) or '-'
                break
        print(','.join(group),a,b,t,f'{float(gap):.14e}',status,ids)

if __name__=='__main__':
    main()
