"""One exact interval per sign cell of the rain inputs. No optimization library."""
from fractions import Fraction as F
C=F('59.4')


def root(a,b,left,right,level):
    assert left!=right
    return a+(b-a)*(level-left)/(right-left)


def join(intervals):
    merged=[]
    for a,b in sorted(intervals):
        assert a<=b
        if not merged or a>merged[-1][1]:
            merged.append((a,b))
        else:
            merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
    return tuple(merged)


def affine(x,y,hours,domain):
    lo,hi=map(F,domain)
    if lo>hi or not 0<=x<=C or y<0:
        raise ValueError('bad initial state')
    knots={lo:(F(x),F(y)),hi:(F(x),F(y))}
    for i,(p,a,r) in enumerate(hours,1):
        p,a,r=map(F,(p,a,r))
        if min(p+a*lo,p+a*hi)<0 or not 0<r<=1:
            raise ValueError('split at zero rain before computing the envelope')
        def inputs(z,stock,shed):
            wet=p+a*z
            allowed=min(wet,10)
            return stock+allowed,shed+wet-allowed
        raw={z:inputs(z,*values) for z,values in knots.items()}
        keys=sorted(knots)
        if a:
            q=(10-p)/a
            for l,h in zip(keys,keys[1:]):
                if l<q<h:
                    t=(q-l)/(h-l)
                    raw[q]=inputs(q,*(u+t*(v-u) for u,v in zip(knots[l],knots[h])))
        keys=sorted(raw)
        crossings=0
        for l,h in zip(keys,keys[1:]):
            u,j=raw[l]
            v,k=raw[h]
            if min(u,v)<C<max(u,v):
                q=root(l,h,u,v,C)
                raw[q]=(C,j+(k-j)*(q-l)/(h-l))
                crossings+=1
        assert crossings<=2
        knots={z:(r*min(pool,C),shed+max(0,pool-C)) for z,(pool,shed) in raw.items()}
        assert len(knots)<=3*i+2
    # Intersect each affine segment with the two closed half-spaces.
    keys=sorted(knots)
    spans=[]
    for l,h in (list(zip(keys,keys[1:])) or [(lo,hi)]):
        start,end=l,h
        for col,level,sign in ((0,50,1),(1,5,-1)):
            u,v=knots[l][col],knots[h][col]
            left,right=(sign*(q-level)>=0 for q in (u,v))
            if not (left or right):
                break
            if not left:
                start=max(start,root(l,h,u,v,level))
            if not right:
                end=min(end,root(l,h,u,v,level))
        else:
            if start<=end:
                spans.append((start,end))
    result=join(spans)
    assert len(result)<=1
    return result,knots


def clipped(x,y,hours,domain):
    lo,hi=map(F,domain)
    if lo>hi:
        raise ValueError('empty bias domain')
    hours=tuple(tuple(map(F,row)) for row in hours)
    keys=sorted({lo,hi}|{-p/a for p,a,r in hours if a and lo<-p/a<hi})
    out=[]
    for l,h in (list(zip(keys,keys[1:])) or [(lo,hi)]):
        fixed=[(p,a,r) if p+a*(l+h)/2>=0 else (0,0,r) for p,a,r in hours]
        out.extend(affine(x,y,fixed,(l,h))[0])
    combined=join(out)
    assert len(combined)<=len(hours)+1
    return combined
