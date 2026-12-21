"""Independent enumeration, commitments, identifier namespaces and bad inputs."""
from itertools import combinations, product
from random import Random
from audit import DEMO, Result, audit, fixture, scenarios


def brute(triples, fixed, parents):
    # Assign each example independently. Compare every pair of examples on
    # opposite sides without building any graph or computing subset sums.
    sizes = set()
    valid = False
    n = len(triples)
    for assignment in product((0,1), repeat=n):
        if any(assignment[i] != int(v == 'test') for i,v in fixed.items()):
            continue
        def conflict(i,j):
            return assignment[i] != assignment[j] and (
                any(a == b for a,b in zip(triples[i],triples[j],strict=True))
                or set(parents.get(i,())).intersection(parents.get(j,())))
        if any(conflict(i,j) for i,j in combinations(range(n),2)):
            continue
        valid = True
        if 0 < sum(assignment) < n:
            sizes.add(sum(assignment))
    return tuple(sorted(sizes)) if valid else None


def reject(records, required=DEMO):
    try:
        audit(records,required)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')


def exhaustive():
    points = list(product((0,1),repeat=3))
    checked = 0
    for mask in range(1,256):
        triples = [t for j,t in enumerate(points) if (mask >> j) & 1]
        last = len(triples)-1
        for fixed in ({}, {0:'train'}, {last:'test'},
                      *([{0:'train',last:'test'}] if last else [])):
            expected = brute(triples,fixed,{})
            data = list(fixture(triples, fixed))
            if expected is None:
                reject(data)
            else:
                assert audit(data,DEMO).possible_test_counts == expected
            checked += 1
    return checked


def by_identity(triples):
    # Independently assign each of the 12 identities to one side.
    # A triple can be used only when all three of its identities agree.
    counts = set()
    for assignment in product((0,1),repeat=12):
        held = 0
        for a,b,c in triples:
            if not assignment[a] == assignment[4+b] == assignment[8+c]:
                break
            held += assignment[a]
        else:
            if 0 < held < len(triples):
                counts.add(held)
    return tuple(sorted(counts))


def protocols():
    expected = {
        'chain': Result((1,4),0,0,(1,4)),
        'committed': Result((1,4),4,0,(1,)),
        'shared_parent': Result((5,),0,0,()),
        'blocked': Result((8,8),0,0,(8,)),
        'full': Result((64,),0,0,()),
        'one_bridge': Result((17,),0,0,()),
    }
    for name, triples, fixed, parents in scenarios():
        records = list(fixture(triples,fixed,parents))
        answer = audit(records,DEMO)
        assert answer == expected[name]
        if len(triples) == 5:
            assert brute(triples,fixed,parents) == answer.possible_test_counts
        else:
            assert by_identity(triples) == answer.possible_test_counts
        Random(411).shuffle(records)
        for rec in records:
            for field in ('storm','surface','path','example'):
                rec[field] = field+'-'+rec[field]
            rec['parents'] = ['source-'+k for k in rec['parents']]
        assert audit(records,list(reversed(DEMO))) == answer
    # Same strings used for unrelated types must not join groups.
    two = [(0,1,2),(1,2,0)]
    assert audit(fixture(two),DEMO) == Result((1,1),0,0,(1,))
    assert audit(fixture(two,{0:'train',1:'test'}),DEMO) == Result((1,1),1,1,(1,))
    reject(fixture(two,{0:'train',1:'test'},{0:['ref'],1:['ref']}))
    for n in (2,3,4):
        full = list(product(range(n), repeat=3))
        assert audit(fixture(full),DEMO) == Result((n**3,),0,0,())
    # Large gaps in the attainable sizes can occur even with many free units.
    sizes = [2,3,7,12]
    blocks = [(i,j+i*20,i) for i,n in enumerate(sizes) for j in range(n)]
    fixed = {0:'test',6:'train'}
    assert audit(fixture(blocks,fixed),DEMO) == Result((2,3,7,12),7,2,(2,5,14,17))


def bad():
    base = list(fixture([(0,1,2)]))
    errors = [[], base[1:], base+[base[0]], [None]+base[1:]]
    for k in base[0]:
        row = base[0].copy()
        row.pop(k)
        errors.append([row]+base[1:])
    for update in ({'variant':'other'}, {'example':' '}, {'parents':'a'}, {'parents':['']},
                   {'parents':['p','p']}, {'storm':'a'}, {'path':'a'}, {'surface':'a'},
                   {'parents':['p']}, {'fixed':'train'}, {'fixed':'unknown'}, {'path':1},
                   {'label':1},{'outcome':0.2},{'storm':' x'}, {'variant':False}):
        errors.append([dict(base[0],**update)]+base[1:])
    for records in errors:
        reject(records)
    for required in ([],[None],[' '],DEMO+DEMO, 'variant'):
        reject(base,required)
    return len(errors)+5


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    protocols()
    print('PASS', exhaustive(),'cases on all 255 grids, three factor enumerations and',
          bad(),'invalid inputs')
