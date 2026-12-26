from fractions import Fraction as Q
from grid_windows import make_cap,greedy
from audit_windows import audit


def branch(times):
    return Q(1),Q(1,4),[(Q(t),Q(t)) for t in times]


def run(m,cases,budget):
    caps = [make_cap(m,3600,*v) for v in cases.values()]
    status,edges = greedy(m,caps,budget)
    first,blocked = audit(m,3600,cases,edges,status,budget)
    return status,edges,first,blocked


def invalid(cases,edges):
    try:
        audit(32,3600,cases,edges,'fits',100)
    except ArithmeticError:
        return
    raise AssertionError('Incorrect greedy boundary accepted')


one = {0:branch([1,701])}
two = {0:branch([1,701]),1:branch([10,110])}
assert run(32,one,32)[0]=='fits'
assert run(32,two,32)[0]=='blocked cell'
assert run(32,one,1)[0]=='over budget'
assert run(32,{1:one[0],0:one[0]},32)[2][0]==0
invalid(one,[0,1,32])
invalid(two,[0,6,32])
invalid({0:branch([1,701,710])},[0,6,32])
n = 0
for m in (2,5,11,32,97):
    for a in (100,500,800):
        for b in (1,50,100,200):
            cases = {0:branch([10,10+a,10+a+b]),1:branch([50,400,950])}
            for budget in (1,20,100):
                run(m,cases,budget)
                n += 1
print('PASS',n,'independent delay audits, tied limits and corrupted intervals')
