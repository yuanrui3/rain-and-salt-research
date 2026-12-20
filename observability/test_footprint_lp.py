"""Closed form, exhaustive controls, and deliberately damaged certificates."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from footprint_lp import constraints, endpoints, certify, neg

P = (Q(1,2),Q(1,2),0)
R = (0,Q(1,2),Q(1,2))


def chain(cap,a,b,lo,hi):
    # Attain extreme feasible values of the common node, then of the last node.
    s = max(0,2*lo-cap,lo-Q(a,2))
    t = min(cap,2*hi,hi+Q(a,2))
    return Q(s+max(0,s-b),2),Q(t+min(cap,t+b),2)


def must_reject(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError('accepted an invalid case')


def check_chain():
    total = 0
    for lo,hi in combinations_with_replacement(range(4),2):
        for a,b in product((0,1,3),repeat=2):
            rows = constraints(3,3,[(0,1,a),(1,2,b)],[(P,lo,hi)])
            got,_ = endpoints(rows,R)
            assert got==chain(3,a,b,lo,hi)
            total += 1
    return total


def check_example():
    rows = constraints(3,160,[(0,1,40),(1,2,40)],[(P,10,10)])
    bounds,proofs = endpoints(rows,R)
    assert bounds==(0,40)
    assert proofs[0][0]==(20,0,0) and proofs[1][0]==(0,20,60)
    assert [((35-x)**2-(55-x)**2) for x in bounds]==[-1800,-200]
    assert endpoints(constraints(3,160,[],[(P,10,10)]),R)[0]==(0,90)
    # q - p is half the difference between the last and first sites.
    diff = tuple(y-x for x,y in zip(P,R))
    assert endpoints(constraints(3,160,[(0,1,40),(1,2,40)],[]),diff)[0]==(-40,40)
    x,w = proofs[1]
    must_reject(lambda:certify(rows,R,((0,20,61),w)))
    must_reject(lambda:certify(rows,R,((20,0,0),w)))
    must_reject(lambda:certify(rows,neg(R),(x,w)))
    must_reject(lambda:certify(rows,R,(x,neg(w))))
    must_reject(lambda:certify(rows,R,(x,w[:-1])))
    unit = constraints(1,1,[],[])
    wrong = ((1-Q(1,2**54),),(1,0))
    must_reject(lambda:certify(unit,(1,),wrong))
    must_reject(lambda:certify(unit,(1.,),wrong))
    must_reject(lambda:certify(unit,(1,),((1,),(1.,0))))


def check_grid():
    # Two times at two sites. Integer-only search misses one extremum.
    edges = [(0,1,1),(1,3,2),(2,3,1),(0,2,2)]
    read = [((Q(1,2),0,0,Q(1,2)),1,1),((0,1,0,0),1,2)]
    rows = constraints(4,4,edges,read)
    fields = [x for x in product([Q(j,2) for j in range(9)],repeat=4)
              if x[0]+x[3]==2 and 1<=x[1]<=2
              and all(abs(x[i]-x[j])<=r for i,j,r in edges)]
    integers = [x for x in fields if all(v.denominator==1 for v in x)]
    assert min(x[1]-x[2] for x in integers)==-1
    assert (Q(1,2),1,Q(5,2),Q(3,2)) in fields
    assert min(x[1]-x[2] for x in fields)==Q(-3,2)
    for c in [(0,1,-1,0),(1,0,0,-1),(1,-1,-1,1),(0,0,0,0)]:
        vals = [sum(s*t for s,t in zip(x,c)) for x in fields]
        lo,hi = endpoints(rows,c)[0]
        assert (lo,hi)==(min(vals),max(vals))
    # Inconsistent measurements can individually be valid.
    conflict = constraints(3,4,[(0,2,1)],[(P,0,0),(R,3,4)])
    must_reject(lambda:endpoints(conflict,R))
    must_reject(lambda:constraints(3,4,[],[(R,2,5)]))
    must_reject(lambda:constraints(3,4,[],[((1,1,1),1,2)]))
    must_reject(lambda:constraints(3,4,[(0,1,-1)],[]))
    must_reject(lambda:endpoints(rows,[1,1]))
    must_reject(lambda:endpoints(rows,[0.,0,1,0]))


if __name__=='__main__':
    check_example()
    print('chain cases',check_chain())
    check_grid()
    print('PASS footprint bounds, four grid objectives and damaged certificates')
