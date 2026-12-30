"""Exact signed stepping, with separate piecewise-affine elimination."""
from fractions import Fraction as F
from cold import identify
assert __debug__

def direct(n,e,z):
    damp=lambda x:min(x,x/2)
    cool,warm=-e*z,damp(1-e*z)
    record=[(1,-cool,None)]
    excess=[]
    for j in reversed(range(n)):
        center=F(2*j+1,2*n)
        q=(1-e*z)/2+e*center
        pulse=-q-cool
        cool,warm=damp(cool+pulse),damp(warm+pulse)
        assert -cool==q
        high=(1+e*(center-F(3,4*n)))/2
        delta=max(-cool,0)-max(-warm,0)
        assert delta>=0
        record.append((1,q,(F(0),high)))
        excess.append(delta-high)
    return record,excess
def segments(n,e,forward):
    # Interpolate the incoming gap at both ends of each current interval.
    pieces=[(F(0),F(1),F(1,2),(1+e)/2,())]
    for j in range(n) if forward else reversed(range(n)):
        new=[]
        q=lambda x:F(1,2)+e*(F(2*j+1,2*n)-x/2)
        high=F(1,2)+e*F(4*j-1,8*n)
        for a,b,left,right,trace in pieces:
            d=lambda x:left+(x-a)*(right-left)/(b-a)
            s,t=left-q(a),right-q(b)
            knots=[a,b]
            if s*t<0:knots.insert(1,a+(b-a)*s/(s-t))
            for l,h in zip(knots,knots[1:]):
                interp=lambda x,y,u:x+(y-x)*(u-a)/(b-a)
                prior=tuple((interp(x,y,l),interp(x,y,h)) for x,y in trace)
                u,v=min(d(l),q(l)),min(d(h),q(h))
                new.append((l,h,(d(l)+u)/2,(d(h)+v)/2,prior+((u-high,v-high),)))
        pieces=new
    assert sum(b-a for a,b,*_ in pieces)==1
    return pieces
def feasible(pieces,mask,slack=F(0)):
    for a,b,_,_,trace in pieces:
        l,h=a,b
        for i,(x,y) in enumerate(trace):
            if not mask>>i&1:continue
            if x==y:
                if x>slack:l,h=1,0
            elif x<y:h=min(h,a+(b-a)*(slack-x)/(y-x))
            else:l=max(l,a+(b-a)*(slack-x)/(y-x))
        if l<=h:return l
    return None
checks=subsets=0
for e in (F(1),F(1,7),F(1,1024)):
    for n in (*range(1,13),16,32,64):
        slack=e/(8*n)
        for j in range(n):
            record,excess=direct(n,e,F(2*j+1,2*n))
            assert excess[n-1-j]==3*slack and all(v<0 for i,v in enumerate(excess) if i!=n-1-j)
            assert identify((1,1),record) is None
            omitted=record[:]
            omitted[n-j]=(1,record[n-j][1],None)
            assert identify((1,1),omitted)!=None
            checks+=1
        assert max(direct(n,e,F(0))[1])==slack
        if n>8:continue
        pieces=segments(n,e,False)
        full=2**n-1
        for mask in range(full+1):
            z=feasible(pieces,mask)
            assert (z==None)==(mask==full)
            if z!=None:
                actual=direct(n,e,z)[1]
                assert all(v<=0 for i,v in enumerate(actual) if mask>>i&1)
            subsets+=1
        assert feasible(pieces,full,slack/2)==None and feasible(pieces,full,slack)==0
        reverse=feasible(segments(n,e,True),full)
        assert reverse==(None if n==1 else F(5,4*n))
assert (checks,subsets)==(570,1530)
demo=segments(2,F(1),False)
assert feasible(demo,1)==0 and feasible(demo,2)==F(5,8)
assert direct(2,F(1),F(3,8))[1][0]==0
print(checks,subsets)
