"""Recheck the qualitative preview comparisons and the three-reading example."""
from fractions import Fraction as F
from pathlib import Path


def check(root):
    text = (root/'observations/results.txt').read_text()
    before,after = text.split('Early vs late RMS.')
    errors = {tuple(w[:3]):F(w[4]) for w in map(str.split,before.splitlines())
              if w and w[0] in ('coarse','learned')}
    drift = {tuple(w[:2]):F(w[3]) for w in map(str.split,after.split('Unequal work.')[0].splitlines())
             if w and w[0] in ('coarse','learned')}
    for method in ('coarse','learned'):
        assert drift[method,'read']==0<drift[method,'commit']
        for time in ('early','late'):
            before = errors[method,'read',time]
            after = errors[method,'commit',time]
            assert before>0
            assert (after<before if method=='coarse' else after>before)
    def warm(samples):
        return samples[-1]>samples[-2]
    assert warm([1,0,1]) and not warm([1,1])
    print('PASS both preview comparisons and saved flag example')


if __name__=='__main__':
    check(Path(__file__).resolve().parents[1])
