"""Independent audit using the sum of squares needed to overturn each comparison."""
from decimal import Decimal as D, localcontext
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).parent


def audit(scores, table, paper):
    with localcontext() as ctx:
        ctx.prec = 80
        n = 164
        tau = D('1e-9')
        data = {}
        assert scores.splitlines()[0]=='pairs 164'
        for line in scores.splitlines():
            a = line.split()
            if a[0] in ('terms','counts','errors') and a[3]=='ice':
                key = a[1],a[2],a[0],a[4]
                assert key not in data
                data[key] = a[5:]
        expected = {(f,c,time,stress) for f,c in [('10','3600'),('2','3600'),('0','3600'),('10','60')]
                    for time in ['early','late'] for stress in ['0','1']}
        def decimal(token):
            x = Fraction(token)
            return D(x.numerator)/x.denominator
        shown = [x.strip('|').split('|') for x in paper.splitlines() if x.startswith('| ')][1:]
        assert len(shown)==8
        counts = {}
        for line in table.splitlines()[1:]:
            f,c,time,stress,*numbers = line.split()
            expected.remove((f,c,time,stress))
            m1,b1,m2,b2,k1,k2,e,u1,u5 = map(decimal,numbers)
            def radius(x):
                base = D(5).scaleb(x.as_tuple().exponent-1)
                return base + int(stress)*(D('1e-11')+abs(x)*tau)
            def err(path):
                return D(data[f,c,'errors',path][2+int(time=='late')])
            terms = list(map(D,data[f,c,'terms',time]))
            p,s,i,ps,pi,si = terms
            def high(x):
                return x+radius(x)
            for path,m,b,k in [('CC',m1,b1,k1),('CF',m2,b2,k2)]:
                assert m==err(path)-radius(err(path))-high(err('FC')) and m>tau
                a2,cross,width = high(p),ps,radius(ps)
                if path=='CC':
                    a2 = sum(map(high,terms))
                    cross += 2*s+si
                    width += 2*radius(s)+radius(si)
                assert b==a2+high(s)-max(0,abs(cross)-width) and b>=m*m
                for j in range(1,n):
                    # Minimize energy for a retained group averaging at most tau.
                    rest = n-j
                    forced = n*m-rest*tau
                    impossible = forced**2 + j*rest*tau**2 > j*n*b
                    assert impossible==(j<=k)
                if c=='3600':
                    for j,floor_um in [(10,'4.59'),(20,'0.032')]:
                        floor = D(floor_um)/1000
                        r = n-j
                        assert m>floor and (n*m-r*floor)**2+j*r*floor**2>j*n*b
                assert k==int(k) and 0<=k<n
            lost,w,t = map(int,data[f,c,'counts',time])
            assert lost+w+t==n and min(lost,w,t)>=0 and w>5
            minimum = n*m2-t*tau+lost*tau
            budget = n*b2-lost*tau**2
            assert minimum>0 and 0<e<=w and abs(e-minimum**2/budget)<D('1e-70')
            for j,u in [(1,u1),(5,u5)]:
                # Least possible sum of squared shares for this split.
                def cost(x):
                    return x*x/j+(1-x)**2/(w-j)
                assert D(j)/w<u<1 and cost(u)>=budget/minimum**2
                assert cost(u-D('1e-18'))<=budget/minimum**2
            key = f,c,time
            if key in counts:
                assert counts[key]==(k1,k2)
            counts[key] = k1,k2
            if stress=='1':
                fine = 'continuous' if f=='0' else f
                label = fine+' / '+c
                row, = [r for r in shown if r[0].strip()==label and r[1].strip()==time]
                vals = [m1*1000,b1*10**6,k1,m2*1000,b2*10**6,k2,e,u1*100,u5*100]
                for token,value,sign in zip(row[2:],vals,[1,-1,0,1,-1,0,1,-1,-1],strict=True):
                    rounded = D(token.strip())
                    if sign:
                        assert 0<=(value-rounded)*sign<D(1).scaleb(rounded.as_tuple().exponent)
                    else:
                        assert value==rounded
        assert not expected


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit((ROOT/'results.txt').read_text(),(ROOT/'omissions.txt').read_text(),
          (ROOT/'Omissions.md').read_text())
    print('PASS 5088 omission boundaries and 32 concentration limits')
