"""Trace the angular example to its four trajectories and check the prose."""
from fractions import Fraction as F
from pathlib import Path
from angular import STATES

HERE = Path(__file__).resolve().parent


def check(doc,supplement):
    rows = [row for row in doc.splitlines() if row.startswith('| ')][1:]
    assert len(rows)==4
    labels = ('Rising b','Falling b','Stable light','Stable material')
    for title,row,(before,after) in zip(labels,rows,STATES.values(),strict=True):
        fields = [cell.strip() for cell in row.strip('|').split('|')]
        assert fields[0]==title
        a,c,b,d,delta = [F(s.replace('−','-')) for s in fields[1:]]
        assert ((a,b),(c,d))==(before,after)
        assert (a*b/2,c*d/2)==(F(1,256),F(3,512))
        assert delta==(d-b)/4
        assert (c*d-a*b)/2==F(1,512)
    for phrase in ('+1/512 at θ = 0','width π/2 integrates the fourth harmonic to zero',
                   'v below 3/2 certifies an increase','u above 3/2 certifies a decrease',
                   'width π/4 centered on zero','multiplier 2/π'):
        assert phrase in doc
    for phrase in ('no matched pair isolating that treatment',
                   'changes of +1/256 and −1/256 under one common light',
                   'These are constructed values.'):
        assert phrase in supplement


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    text = (HERE/'Angular.md').read_text()
    supp = (HERE.parent/'SUPPLEMENT.md').read_text()
    check(text,supp)
    for token in ('3/128','−1/256','3/8','v below','u above','2/π','constructed values'):
        try:
            check(text.replace(token,'1'),supp.replace(token,'1'))
        except AssertionError:
            continue
        raise AssertionError('unchecked edit '+token)
    print('Angular examples, common-light signs, interpretation and seven mutations checked')
