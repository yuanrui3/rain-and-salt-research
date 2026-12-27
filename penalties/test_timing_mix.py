"""Check strict timing mixtures and reconcile the paper with the training replay."""
from itertools import product
from pathlib import Path
import timing_mix as m


def checks():
    e = m.EPS
    good = (2*e,2*e)
    none = (False,)*6
    cases = [
        ([good]*3, (True,)*5+(False,)),
        ([good,good,(e,e)],none),
        ([good,good,(0,0)],none),
        ([good,(0,2*e),(2*e,0)],none),
        ([good,(0,3*e),(3*e,0)],(False,True,False,False,True,True)),
        ([good,(0,4*e),(3*e/2,0)],(False,False,False,False,True,True)),
        ([good,good,(e,2*e)],(False,True,True,False,True,False))]
    for rows,expected in cases:
        for method in (m.eligibility,m.oracle):
            assert method(rows,True)==expected
            assert method(rows,False)==none
            backwards = [(y,x) for x,y in rows]
            assert method(backwards,True)==(expected[2],expected[1],expected[0],*expected[3:])
    # Each breakpoint of this integer grid lies on a twelfth.
    data = tuple(product(range(-1,4),repeat=2))
    masks = {(a,b):sum(1<<j for j in range(25) if (24-j)*a+j*b>24) for a,b in data}
    for triple in product(data,repeat=3):
        x,y,z = map(masks.get,triple)
        mask = x&y&z
        late,mid,early = (bool(mask&(1<<j)) for j in (0,12,24))
        truth = late,mid,early,late and early,bool(mask),bool(mask) and not (late or early)
        assert m.eligibility([(a*e,b*e) for a,b in triple],True)==truth


def verify():
    checks()
    paper = Path(__file__).with_name('TimingMix.md').read_text().splitlines()
    lines = list(m.report())
    assert len(lines)==13
    for i in range(1,13,3):
        mode,source,*nums = lines[i].split()
        late,equal,early,every,some,inside,keep = map(int,nums)
        assert some==late+early-every+inside and keep<=every<=equal<=some<=164
        assert paper.count('| '+' | '.join((mode.title(),source.title(),*nums))+' |')==1
        assert lines[i+1:i+3]==['failed_original late 1 1 1','failed_original early 0 3 3']
    print(*lines,sep=chr(10))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
