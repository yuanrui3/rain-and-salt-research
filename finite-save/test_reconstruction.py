"""Small invented path joins. No study trajectory or material evaluation."""
from fractions import Fraction as Q
from reconstruction import build,variants
from layout import point
from measure import changed


def branch(start):
    positions = [point(Q(start+3*k,20)) for k in range(6)]
    groups = [(0,0,[(k,1,0)]) for k in range(6)]
    return changed([(20,1)]*6,groups,positions,lambda j,f:(j,f))


base = build([branch(1),branch(2),branch(3)])
# The first six cuts change two different times per branch. After cut
# twelve the common center at path six still incurs at most two in each.
# Path twelve includes the thirteenth cut at its upper endpoint.
assert base[0]==(point(Q(13,20)),point(Q(13,40)))
assert base[1]==(point(Q(1)),point(Q(19,20)))
assert len(base)==2
tables = variants(base)
assert len(tables)==13 and tables[None,None]==base
for p in (16,24,32,48):
    assert tables[p,p]==list(zip([e for e,h in tables[p,None]],
                                  [h for e,h in tables[None,p]],strict=True))
print('PASS invented shared centers, joins and thirteen configurations')
