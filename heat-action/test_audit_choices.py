"""Bracket and witness tests without simulated pond histories."""
from fractions import Fraction as Q
from random import Random
from audit_choices import translated,regroup,verify,recount
from choices import minimum,events,violations,Plan


def reject(fn,*args):
    try:
        fn(*args)
    except (AssertionError,ArithmeticError):
        return
    raise AssertionError('Invalid proof accepted')


def fixture(cuts,m,s):
    steps = [[(0,i,i+1)] for i in range(len(cuts))]
    return translated(2,cuts,steps,[[(i,i) for i in range(len(cuts)+1)]],m,s)


reject(fixture,[(Q(1,5),Q(1,5))],5,1)
reject(fixture,[(Q(19,50),Q(21,50))],5,1)
reject(fixture,[(Q(1,10),Q(1,10)),(Q(3,10),Q(3,10))],5,1)
assert fixture([(Q(1,10),Q(1,10))],5,1)==[(0,2,0,0)]
rows = [(1,(2,0)),(3,(2,0))]
reject(verify,rows,Plan((1,),((2,3,(2,0)),),None),5)
reject(verify,rows,Plan((2,),((2,3,(2,1)),),None),5)
reject(verify,rows,Plan((),(),(1,(2,0))),5)
rng = Random(42)
for trial in range(400):
    m = rng.randint(3,30)
    s = rng.randrange(1,m)
    cells = sorted(rng.sample(range(m),rng.randrange(m+1)))
    cuts,steps,histories = [],[],[[(0,0)] for _ in range(3)]
    for i,r in enumerate(cells,1):
        cuts.append((Q(100*r+2*i,100*m),Q(100*r+2*i+1,100*m)))
        step = []
        for k in rng.sample(range(3),rng.randint(1,3)):
            step.append((k,histories[k][-1][1],i))
            histories[k].append((i,i))
        steps.append(step)
    data = translated(3,cuts,steps,histories,m,s)
    base = [(cell,3,k) for cell,step in zip(cells,steps,strict=True) for k,_,_ in step]
    for mode in ('paired','original','separate'):
        a = events(base,m,s,mode)
        b = regroup(data,mode)
        assert a==b
        result = minimum(a)
        size = verify(b,result,m)
        if size is not None:
            assert size==4*len(result.points) and recount(b,result.points)[1]==0
        assert recount(b,(s,))==violations(a,(s,))
print('PASS 1200 paired, original and separate audits plus ambiguity and false proof controls')
