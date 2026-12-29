"""Sharp payoff ranges under one binary delay with a fixed marginal."""
from fractions import Fraction as F

def bounds(masses,q,first,second):
    """Return (minimum, maximum), each with joint delayed state masses."""
    if (not masses or len(masses)!=len(first) or len(first)!=len(second)
            or any(type(x) is not F or x<=0 for x in masses) or sum(masses)!=1
            or type(q) is not F or not 0<=q<=1):
        raise ValueError('invalid probabilities or dimensions')
    for table in (first,second):
        if any(len(row)!=2 or any(type(x) not in (int,F) for x in row) for row in table):
            raise ValueError('expected exact prompt and delayed payoffs')
    rows=[(a-c,b-d) for (a,b),(c,d) in zip(first,second)]
    base=sum(p*x for p,(x,_) in zip(masses,rows))
    change=[y-x for x,y in rows]
    def extreme(reverse):
        remaining=q
        allocation=[F(0)]*len(rows)
        for i in sorted(range(len(rows)),key=change.__getitem__,reverse=reverse):
            allocation[i]=min(masses[i],remaining)
            remaining-=allocation[i]
        assert remaining==0
        return base+sum(x*d for x,d in zip(allocation,change)),tuple(allocation)
    return extreme(False),extreme(True)

def span(p,q,a,b):
    return tuple(v for v,_ in bounds(p,q,a,b))

def regret(p,q,action,options):
    return max(span(p,q,alternative,action)[1] for alternative in options)

def examples():
    p=(F(3,5),F(2,5))
    a=((1,-1),(-1,1))
    b=((1,1),(-1,-1))
    home=((0,0),)*2
    mix=tuple(tuple(F(x+y,2) for x,y in zip(r,s)) for r,s in zip(a,b))
    print('example 1: delay, min/max A-B, worst regret A B fallback equal_mix')
    for k in range(11):
        q=F(k,10)
        print(q,*span(p,q,a,b),*(regret(p,q,c,(a,b,home)) for c in (a,b,home,mix)))
    p=(F(1,5),)*5
    a=((1,-1),)*2+((1,1),)*3
    b=((1,-1),)*2+((-1,-1),)+((1,1),)*2
    home=((0,0),)*5
    q=F(2,5)
    print('example 2: bounds')
    for label,u,v in (('A',a,home),('B',b,home),('A-B',a,b)):
        print(label,*span(p,q,u,v))
    x,y=span(p,q,a,home)
    u,v=span(p,q,b,home)
    print('separate subtraction',x-v,y-u)

if __name__=='__main__':examples()
