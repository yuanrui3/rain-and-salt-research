from fractions import Fraction as F
assert __debug__
def simulate(n,z,e,ascending):
    start=1 if ascending else 2*n-1
    pulses=[-e*z,-F(1,2)+3*e*z/2-e*F(start,2*n)]+[(-1 if ascending else 1)*e/n]*(n-1)
    x,y=F(0),F(1)
    errors=[]
    for i,p in enumerate(pulses):
        x+=p
        y+=p
        if x>0:x/=2
        if y>0:y/=2
        if i:
            j=i-1 if ascending else n-i
            assert -x==F(1,2)+e*(F(2*j+1,2*n)-z/2)
            errors.append(-x+min(y,0)-(F(1,2)+F(4*j-1,8*n)*e))
    return errors
k=0
for n in (*range(1,13),16,32,64):
    for e in (F(1),F(1,7),F(1,1024)):
        target=F(5,4*n)
        for z in sorted({F(0),F(1),min(1,target),min(1,target-F(1,100*n)),min(1,target+F(1,100*n))}):
            a=simulate(n,z,e,True)
            d=simulate(n,z,e,False)
            assert (max(a)<=0)==(z>=target)
            if z==target:assert a[0]==0 and a[1]==-e/(8*n)
            assert max(d)>=e/(8*n)
            k+=1
assert k==216
print(k,'direct paired controls')
