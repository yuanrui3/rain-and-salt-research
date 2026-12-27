"""Exact endpoint relations for independently processed overlapping segments."""
from itertools import product
from gap_unequal import support
from gap_window import example


def canonical(a,b,c,d,e,f):
    # x in [a,b], y in [c,d], y-x in [e,f].
    if a>b or c>d or e>f or d-a<e or c-b>f:
        return None
    return max(a,c-f),min(b,d-e),max(c,a+e),min(d,b+f),max(e,c-b),min(f,d-a)


def join(left,right):
    if left is None or right is None:
        return None
    a,b,l,r,e,f = left
    s,t,c,d,g,h = right
    p,q = max(l,s),min(r,t)
    if p>q:
        return None
    return canonical(max(a,p-f),min(b,q-e),max(c,p+g),min(d,q+h),e+g,f+h)


def forget(z):
    if z is None:
        return None
    a,b,c,d,_,_ = z
    return a,b,c,d,c-b,d-a


def point(x,y,n=2,r=1):
    a,b = max(0,x-r,y-r),min(n,x+r,y+r)
    return canonical(a,b,a,b,0,0)


def edge(x,y,u,v,a,b,n=2,r=1):
    return canonical(max(0,x-r,y-r),min(n,x+r,y+r),max(0,u-r,v-r),min(n,u+r,v+r),
                     max(u-x-a,v-y-b),min(u-x+a,v-y+b))


def pieces(x,y,a,b):
    return [edge(x[i],y[i],x[i+1],y[i+1],p,q)
            for i,(p,q) in enumerate(zip(a,b,strict=True))]


def project(z,n=2):
    if z is None:
        return set()
    a,b,c,d,e,f = z
    return {(x,y) for x,y in product(range(n+1),repeat=2) if a<=x<=b and c<=y<=d and e<=y-x<=f}


def extrema(pairs):
    if not pairs:
        return None
    columns = zip(*[(x,y,y-x) for x,y in pairs],strict=True)
    return tuple(v for col in columns for v in (min(col),max(col)))


def audit(t):
    strings = list(product(range(3),repeat=t))
    limits = list(product((1,2),repeat=t-1))
    sets = {(x,a):support(x,a,strings) for x in strings for a in limits}
    total = feasible = extra = 0
    for (x,a),(y,b) in product(sets,repeat=2):
        pairs = {(z[0],z[-1]) for z in sets[x,a]&sets[y,b]}
        parts = pieces(x,y,a,b)
        z = point(x[0],y[0])
        for part in parts:
            z = join(z,part)
        assert z==extrema(pairs) and project(z)==pairs
        assert join(z,point(x[-1],y[-1]))==z
        total += 1
        feasible += bool(pairs)
        if t==4:
            i,j,k = parts
            assert join(join(i,j),k)==join(i,join(j,k))==z
            p,q,r = map(forget,parts)
            relaxed = join(join(p,q),r)
            assert relaxed is not None or z is None
            extra += relaxed is not None and z is None
    print(t,total,feasible,extra if t==4 else '-')


def long_cases():
    for t in range(3,129):
        x,y,a,b = example(t)
        parts = pieces(x,y,a,b)
        mid = point(x[1],y[1])
        for p in parts[1:-1]:
            mid = join(mid,p)
        assert mid==(0,1,0,1,0,0)
        assert join(join(parts[0],mid),parts[-1]) is None
        assert join(parts[0],join(forget(mid),parts[-1])) is not None
    print('lengths 3-128: exact rejects 126, central marginals accept 126')


if __name__=='__main__':
    print('length assignments feasible false_positives_without_differences')
    for t in range(1,5):
        audit(t)
    long_cases()
