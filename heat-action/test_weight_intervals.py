"""Compare polynomial certificates with edge operations and exact probes."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product,combinations_with_replacement
from pathlib import Path
from weight_intervals import classify,patterns,robust
from pooled_identification import criterion


def reversed_product(p):
    a,b,c,d = p[:4]
    if a==b or c==d or {a,b}=={c,d}:
        return False
    return p[4:] in ((b,a,c,d),(a,b,d,c),(d,c,a,b),(c,d,b,a))


def bounds(p):
    rows = p[:4],p[4:]
    # Use raw endpoint tables. Integer values suffice to realize both extremes.
    ratios = set()
    for values in product((-1,0,1),repeat=max(p)+1):
        A = I = 0
        for w,row in zip((3,2),rows):
            a,b,c,d = (values[k] for k in row)
            A += w*((a-b)**2+(c-d)**2)
            I += w*(a+d-b-c)**2
        if I:
            ratios.add(Q(A,2*I))
        else:
            assert A==0
    assert (min(ratios),max(ratios))==(Q(5,12),Q(5,8))


counts = Counter()
sizes = Counter()
for p in patterns():
    result = classify(p)
    counts[result] += 1
    assert (len(set(result))>1)==reversed_product(p)
    if reversed_product(p):
        sizes[len(set(p))] += 1
        bounds(p)
    for w,expected in zip((Q(193,2),1,Q(1,97)),result):
        ratio,_ = criterion([(w,p[:4]),(1,p[4:])])
        assert (ratio is not None)==expected
assert sizes=={3:16,4:4}
assert counts=={(True,True,True):698,(False,False,False):3422,(False,True,False):20}
print('PASS 4140 partitions, both open weight intervals, 12420 exact probes, 20 reversal ranges')


def polynomial_oracle(rows):
    # The minors are homogeneous quadratics in the weights. Three distinct
    # values in each coordinate suffice by tensor product interpolation.
    return all(criterion(list(zip(weights,rows)))[0] is not None
               for weights in product((1,2,3),repeat=len(rows)))


for p in patterns():
    assert robust([p[:4],p[4:]])==all(classify(p))
# Compress the triple grid by using representatives of each edge type.
pool = ('AAAA','AAAB','AABC','AACA','ABAB','ABBA','BCCB','CACA','ABBC','ABCD')
tested = passed = 0
for rows in combinations_with_replacement(pool,3):
    assert robust(rows)==polynomial_oracle(rows)
    tested += 1
    passed += robust(rows)
assert robust(['ABAB','ABAB','ABBA']) and not robust(['ABAB','ABAB'])
assert not robust(['AAAB','ABCB'])
print('PASS positive reweighting for 4140 pairs and',tested,'triple grids,',passed,'robust triples')

# Reconstruct the illustrative table independently from the printed predictions.
doc = Path(__file__).with_name('WeightIntervals.md').read_text()
table = [r.split('|')[1:-1] for r in doc.splitlines() if r.startswith('| 0.')]
assert len(table)==2
for (levels,e,i,a),expected in zip(table,(Q(1,4),Q(17,100))):
    values = [Q(z.strip()) for z in levels.split(',')]
    assert len(values)==4 and all(0<=z<=1 for z in values)
    errors = [z-Q(1,2) for z in values]
    x,y = errors[1]-errors[0],errors[3]-errors[2]
    assert sum(z*z for z in errors)/4==Q(e.strip())==Q(13,200)
    assert (3*(x-y)**2+2*(x+y)**2)/5==Q(i.strip())==Q(2,5)
    assert (x*x+y*y)/2==Q(a.strip())==expected
print('PASS both roughness lookups at fixed target, matching endpoint and interaction losses')
