"""Enumerate small assignments independently and reject invalid certificates."""
from itertools import permutations, product
from join_bounds import certify, minimize, indicator

def reject(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("accepted invalid case")

if not __debug__:
    raise SystemExit("Enable assertions")
eps = 1e-12
assert indicator([0.], [eps, -eps, eps*2, -eps*2], 1) == [[0,0,1,0]]
assert indicator([0.], [eps, -eps, eps*2, -eps*2], -1) == [[0,0,0,1]]
for bad in (float("nan"), float("inf"), -float("inf")):
    reject(indicator, [0.], [bad], 1)
    reject(indicator, [bad], [0.], -1)
cost = [[1,0],[0,1]]
all_edges = [[True]*2 for _ in range(2)]
reject(certify,cost,all_edges,[1,1],[0,0],[0,0])
reject(certify,cost,all_edges,[0,1],[1,1],[0,0])
reject(certify,cost,all_edges,[1,0],[0,1],[0,0])
reject(certify,cost,[[True,False],[True,True]],[1,0],[0,0],[0,0])
checked = 0
for bits in product((False,True), repeat=9):
    edges = [bits[i:i+3] for i in (0,3,6)]
    perms = [p for p in permutations(range(3)) if all(edges[i][j] for i,j in enumerate(p))]
    for x,y in [([0.,0.,1.],[1.,1.,0.]),([0.,1.,2.],[2.,0.,1.]),([eps,0.,eps],[eps,2*eps,0.])]:
        for sign, inv in product((1,-1),(0,1)):
            table = [[v ^ inv for v in row] for row in indicator(x,y,sign)]
            if not perms:
                reject(minimize,table,edges)
            else:
                want = min(sum(int(sign*(y[j]-x[i])>eps) ^ inv for i,j in enumerate(p)) for p in perms)
                value, perm = minimize(table,edges)
                assert value == want and tuple(perm) in perms
            checked += 1
assert checked == 6144
print("PASS 6144 small assignment checks, threshold, missing and certificate controls")
