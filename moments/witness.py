"""Check the pointwise witness and lower bound with exact rational arithmetic."""
from fractions import Fraction
from itertools import combinations_with_replacement


def main():
    checked = positive = tight_positive = 0
    for n in range(1,9):
        for values in combinations_with_replacement(range(-4,5), n):
            for h in (-3,-2,-1):
                witness = [(h-v)*(v-1)**2 for v in values]
                assert all((w>0)==(v<h) for w,v in zip(witness,values))
                denominator = n*sum(w*w for w in witness)
                lower = (Fraction(max(sum(witness),0)**2,denominator)
                         if denominator else Fraction(0))
                truth = Fraction(sum(v<h for v in values),n)
                assert 0 <= lower <= truth
                checked += 1
                positive += int(lower > 0)
                tight_positive += int(lower == truth > 0)
    assert (checked, positive, tight_positive) == (72927,28779,720)
    print('PASS 72927 discrete checks, 28779 positive bounds, 720 positive equalities')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
