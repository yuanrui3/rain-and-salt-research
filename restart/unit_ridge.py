"""Two roots of the normalized synthetic sign at fixed nonzero slope."""
from ridge_threshold import coefficients,point,add,mul,power,scale,Q

BOUND=2*(Q(14,100)*Q(3,2)/Q(138,100))**2

def product(p,r):
    z=[point(0)]*(len(p)+len(r)-1)
    for i,v in enumerate(p):
        for j,u in enumerate(r):
            z[i+j]=add(z[i+j],mul(v,u))
    return z

def numerator(s):
    # s denotes squared length of the fixed input slope.
    assert 0<=s<=BOUND
    t,p=coefficients()
    raw=[point(0)]+[scale(v,Q(292,800)) for v in p]+[point(0)]
    extra=[point(s*Q(5,128))]
    for j in [-3,1,0]:
        parts=[point(Q(65,100)),scale(power(t,j),Q(422,100)),scale(power(t,2*j),Q(65,100))]
        extra=product(extra,parts)
    return [add(u,v) for u,v in zip(raw,extra,strict=True)]

def evaluate(poly,x):
    v=point(0)
    for c in reversed(poly):v=add(scale(v,x),c)
    return v

def isolate(poly,left,right,direction):
    for _ in range(38):
        x=(left+right)/2
        a,b=scale(evaluate(poly,x),direction)
        if b<0:left=x
        else:
            assert a>0
            right=x
    assert scale(evaluate(poly,left),direction)[1]<0<scale(evaluate(poly,right),direction)[0]
    return left,right

def main():
    limit=numerator(BOUND)
    raw=numerator(Q(0))
    assert all(a[0]>=b[0] and a[1]>=b[1] for a,b in zip(limit,raw))
    assert limit[0][0]>0 and limit[-1][0]>0
    assert max(limit[i][1] for i in [1,2])<0 and min(raw[i][0] for i in [3,4,5])>0
    assert evaluate(limit,Q(1,2))[1]<0
    assert evaluate(raw,Q(2))[0]>0
    print('upper k squared',BOUND)
    print('coefficient upper bounds',*(float(c[1]) for c in limit))
    print('negative witness upper',float(evaluate(limit,Q(1,2))[1]))
    for s in [BOUND,Q(1,100)]:
        p=numerator(s)
        for a,b,d in [(Q(0),Q(1,2),-1),(Q(1,2),Q(2),1)]:
            x,y=isolate(p,a,b,d)
            print(s,d,float(x),float(y))
if __name__=='__main__':main()
