"""Exact scalar control for the cutoff in Residual.md. No dynamics or data."""
from fractions import Fraction as F
from pathlib import Path


def check():
    # Measure time-24 runoff in units of the last slope times 1 mm.
    # The unknown positive ratio a = lambda_23/(2 lambda_24)
    # is below 1/94 since exp(-1/48) > 47/48.
    rho = F(19,20)
    assert (1-F(47,48))/(2*F(47,48)) == F(1,94)
    assert rho/94 < 1 and 2-rho > 1
    # At x-c_24=1 the last hinge is active and all others inactive.
    # Store affine expressions as (constant, coefficient of a).
    center = (1,0)
    def deviation(v):
        knot = (0,-v)
        code = (knot[0],knot[1]+v)
        assert code == (0,0)
        runoff = (1-knot[0],-knot[1])
        assert runoff[0] == center[0]
        return runoff[1]-center[1]
    signs = deviation(rho),deviation(-rho)
    assert signs == (rho,-rho)
    def value(pair):
        success = F(3*int(pair[0] <= 0)+int(pair[1] <= 0),4)
        return 2*success-1
    assert value((0,0)) == 1
    outcomes = value(signs),value(signs[::-1])
    assert outcomes == (F(-1,2),F(1,2))
    assert sum(outcomes) == 0 and sum(max(0,v) for v in outcomes)/2 == F(1,4)
    assert '1/4 expected payoff' in Path(__file__).with_name('Residual.md').read_text()
    print('PASS symbolic threshold deviations and value under swapped order')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
