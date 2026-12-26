from fractions import Fraction as Q
from query_records import run_branch,WIDTHS

edges = [Q(0),Q(1,3),Q(1)]
cuts = [Q(1,7),Q(1,5),Q(7,9)]
rows = [[(0,0),(1,1),(3,2)],[(0,0),(2,1)],[(0,0)]]
expected = {}
for b in WIDTHS:
    def code(p):
        return int(p*(2**b-1)+Q(1,2))
    expected[b] = {0:{0:code(3*cuts[0]),1:code(3*cuts[1])},
                   1:{0:code((3*cuts[2]-1)/2)}}
calls = []
def sample(x,keys):
    if keys is None:
        calls.append(x)
        keys = range(3)
    values = [(x>cuts[0])+(x>cuts[2]),int(x>cuts[1]),0]
    return [values[k] for k in keys]
brackets = [(x,x) for x in cuts]
ok,fail = run_branch(-2,edges,sample,rows,brackets,expected)
assert not fail and len(ok)==3 and calls==[edges[0],edges[1],edges[1],edges[2]]
assert all(item[0].changed==3 for item in ok.values())
bad = expected.copy()
bad[4] = {}
ok,fail = run_branch(-2,edges,sample,rows,brackets,bad)
assert set(ok)=={1,8} and fail[4][0]=='failed'
def wrong(x,keys):
    out = sample(x,keys)
    if x==edges[1] and keys is None:
        out[0] = 0
    return out
ok,fail = run_branch(-2,edges,wrong,rows,brackets,expected)
assert not ok and all(fail[b][:3]==('failed',0,1) for b in WIDTHS)
# Move one switch onto the first query. No code may settle this tie.
cuts[0] = Q(1,6)
brackets[0] = (cuts[0],cuts[0])
ok,fail = run_branch(-2,edges,sample,rows,brackets,expected)
assert not ok and all(fail[b][:3]==('unresolved',0,2) for b in WIDTHS)
print('PASS two records, shared endpoints, a failed width and three unresolved probes')
