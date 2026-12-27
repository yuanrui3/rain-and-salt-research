"""Compare intervals directly, and keep the alternative assumptions separate."""
from fractions import Fraction as F
from pathlib import Path
from transfer import load, lower, rows, table


def check(root):
    ds, limits = load(root)
    report = (root/'snow-code/Transfer.md').read_text()
    assert [s for s in report.splitlines() if s.startswith('| ')][1:] == list(table(root))
    outcomes = []
    for errors in limits.values():
        certified = []
        for d,u in zip(ds,errors,strict=True):
            # Normalize the original sum to 2. Apply the worst independent
            # perturbations before forming the two model tolerance intervals.
            a,b = (1+d)*(1-u), (1-d)*(1+u)
            assert a > b > 0
            t = lower(d,u)
            assert a*(1-t) == b*(1+t)
            reject = 95*a > 105*b
            if not reject:
                constant = 95*a/100
                assert 95*b <= 100*constant <= 105*b
            assert reject == (t>F(1,20))
            certified.append(reject)
        outcomes.append(sum(certified))
    assert outcomes == [3,3,2,0]
    assert lower(F(1,20),F(0)) == F(1,20)
    assert lower(F(1,20),F(1,10)) == 0
    for study, prefix, decision in [('receiver',['41/20'],'compatible'),
                                     ('aperture-balance',['41/20','0'],'excluded'),
                                     ('normal-tilt',['2'],'compatible')]:
        data = [r[len(prefix):] for r in rows(root/study/'results.txt')
                if r[:len(prefix)]==prefix and r[len(prefix)] in ('S1','S2','S3')]
        assert [r[0] for r in data] == ['S1','S2','S3']
        assert all(r[-1]==decision for r in data)
    point, = [line for line in (root/'aperture-balance/Gain.md').read_text().splitlines()
              if line.startswith('| point |')]
    assert point.split('|')[-2].strip() == 'E / EFF'
    paper = (root/'PAPER.md').read_text()
    for phrase in ('66-byte table preserves the 5% exclusion for all three specimens',
                   '46-byte table fitted at 2% certifies two specimens.',
                   'The third remains open under that error bound.',
                   'We varied detector weighting, normal tilt and calibration separately',
                   'allowance of up to 2% per view',
                   'only the first specimen still excludes a fit.',
                   'cannot exceed the reading at 70° and 60°'):
        assert paper.count(phrase)==1
    print('PASS 12 compression decisions and nine separate physical-model comparisons')


if __name__=='__main__':
    check(Path(__file__).resolve().parents[1])
