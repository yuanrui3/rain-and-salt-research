"""Interior roots of the integer segments. Use rational ceiling coordinates."""
from clip_segments import F,value


def sign(x):
    return (x>0)-(x<0)


def count(p,l,r):
    # Independent count by the quadratic formula, without evaluating a radical.
    a,b,c = p
    if not a:
        return int(bool(b) and l<F(-c,b)<r)
    if a<0:
        a,b,c = -a,-b,-c
    d = b*b-4*a*c
    if d<0:
        return 0
    if not d:
        return int(2*a*l < -b < 2*a*r)
    def compare(s,t):
        # sign of s sqrt(d) - (2at + b)
        x = 2*a*t+b
        return s if s*x<=0 else s*sign(d-x*x)
    return sum(compare(s,l)>0 and compare(s,r)<0 for s in (-1,1))


def interior(p,l,r,unit):
    a,b,c = p
    cuts = [F(l),F(r)]
    if a and l<F(-b,2*a)<r:
        cuts.insert(1,F(-b,2*a))
    roots = []
    if len(cuts)==3 and value(p,cuts[1])==0:
        roots.append((cuts[1],cuts[1],'tangent'))
    for u,v in zip(cuts,cuts[1:]):
        initial = sign(value(p,u))
        if initial*sign(value(p,v))>=0:
            continue
        while unit/u-unit/v>F(1,10**11) or u==l or v==r:
            t = (u+v)/2
            mid = sign(value(p,t))
            if not mid:
                u = v = t
                break
            if mid==initial:
                u = t
            else:
                v = t
        roots.append((u,v,'cross'))
    assert len(roots)==count(p,l,r)
    return roots


def scan(parts,unit):
    isolated,flat = [],[]
    prev = None
    for l,r,p in parts:
        if prev is not None:
            end,q = prev
            assert end==l and value(q,l)==value(p,l)
            if any(q) and any(p) and value(q,l)==0:
                left = sign(-2*q[0]*l-q[1]) or sign(q[0])
                right = sign(2*p[0]*l+p[1]) or sign(p[0])
                isolated.append((F(l),F(l),'break-cross' if left!=right else 'break-touch'))
        if not any(p):
            if flat and flat[-1][1]==l:
                flat[-1] = (flat[-1][0],r)
            else:
                flat.append((l,r))
        else:
            isolated.extend(interior(p,l,r,unit))
        prev = r,p
    return isolated,flat
