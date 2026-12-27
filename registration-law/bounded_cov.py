"""Balanced signed perturbations of independent shifts on a half-period grid."""
from fractions import Fraction as F
from calibrate import controls
from cells import envelopes


def balanced(scores):
    assert len(scores)%2==0
    order = sorted(range(len(scores)),key=lambda i:-scores[i])
    top = set(order[:len(scores)//2])
    return [1 if i in top else -1 for i in range(len(scores))]


def design(lo,hi):
    n = len(lo)//2
    scores = [(lo[i][j]+lo[i+n][j+n]-hi[i+n][j]-hi[i][j+n],
               hi[i][j]+hi[i+n][j+n]-lo[i+n][j]-lo[i][j+n])
              for i in range(n) for j in range(n)]
    signs = balanced([a for a,b in scores])
    lower = sum(a if s>0 else -b for (a,b),s in zip(scores,signs))
    upper = sum(b if s>0 else -a for (a,b),s in zip(scores,signs))
    # Choosing + over - gains b+a in the optimistic relaxation.
    best = balanced([a+b for a,b in scores])
    cap = sum(b if s>0 else -a for (a,b),s in zip(scores,best))
    return signs,(lower,upper,cap)


def report(check=None):
    fields,_,_ = controls()
    signs,vals = design(*envelopes(fields,128,-1))
    for amplitude in (F(1,2),F(1)):
        out = tuple(amplitude*k/65536 for k in vals)
        print(amplitude,*out)
        if check:
            check(fields,signs,amplitude,out)


if __name__=='__main__':
    report()
