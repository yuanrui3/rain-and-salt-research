"""Measure the weakest local signal and check two finite contrasts."""
from design import solve, close, inputs
import numpy as np

NAMES = ('Full','Planar','Ring','Masked','Noisy')


def run():
    assert inputs('Planar')[0] == inputs('Masked')[0]
    assert inputs('Full')[0] == inputs('Noisy')[0]
    cells = {}
    print('layout p sigma rows raw_rank amplitude_rank projected_rank fixed_min s1 s2 s3 class flip finite1 finite01 negative1 negative01 flip1 flip01')
    for name in NAMES:
        for p in (4,16,64):
            for sigma in (.001,.01):
                ranks,values,kind,checks = solve(name,p,sigma)
                fixed,_,_,weakest = values
                details = ['-']*6
                if checks:
                    scores,negative = zip(*checks, strict=True)
                    details = [*(f'{s:.10f}' for s in scores),*negative,
                               *((s>=1)!=(weakest>=1) for s in scores)]
                print(name,p,sigma,*ranks,*(f'{x:.10f}' for x in values),kind,
                      (fixed>=1)!=(weakest>=1),*details)
                key = (name,p,sigma)
                assert key not in cells
                cells[key] = (ranks,values,kind,checks)
                if name == 'Masked':
                    prior = cells['Planar',p,sigma]
                    assert ranks == prior[0] and kind == prior[2] and not checks
                    close(values,prior[1])
                if sigma==.01:
                    previous = cells[name,p,.001]
                    assert previous[0] == ranks and len(checks)==len(previous[3])
                    close(previous[1],10*values)
                    for (f,n),(old,m) in zip(checks,previous[3],strict=True):
                        close(old,f*10)
                        assert n == m
    assert len(cells)==30
    print('PASS derivative, projection, nuisance gain, unit, permutation, mask, noise and finite checks')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
