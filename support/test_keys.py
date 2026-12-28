"""Validate a fixed synthetic capture by site before aggregating."""
import math
import compare
if not __debug__:
    raise SystemExit("Enable assertions")

def checked(rows,reference):
    seen={}
    for key,values in rows:
        if key in seen or key not in reference:
            raise ValueError("unexpected site")
        if len(values)!=3 or not all(math.isclose(v,r,abs_tol=1e-12,rel_tol=0) for v,r in zip(values,reference[key])):
            raise ValueError("wrong score at site")
        seen[key]=values
    if seen.keys()!=reference.keys():
        raise ValueError("missing site")
    return seen

a,x=compare.scores(8)
b,y=compare.scores(10)
assert all((s[a&~b]==0).all() and ((s[b]>0)==(t[b]>0)).all() and (t[b]>0).sum()==41 for s,t in zip(x,y))
keys=list(map(tuple,compare.f.XY[b]))
ref=dict(zip(keys,zip(*(t[b] for t in y)),strict=True))
assert len(ref)==110
rows=list(ref.items())
assert checked(rows[::-1],ref)==ref
zero=[k for k,v in rows if v[1]==0]
pos=[k for k,v in rows if v[1]>0]
assert (len(zero),len(pos))==(69,41)
assert min(ref[k][1] for k in pos)>1e-12
def reject(r):
    try:
        checked(r,ref)
    except ValueError:
        return
    raise AssertionError('bad join accepted')
reject(rows[:-1])
reject(rows[:-1]+rows[:1])
reject(rows[:-1]+[((99,99),rows[-1][1])])
for i in zero:
    for j in pos:
        reject([(k,ref[j] if k==i else ref[i] if k==j else v) for k,v in rows])
print('PASS strata, reversed rows, incomplete, duplicate, foreign and 2829 mismatched pairs')
