"""Synthetic replay verification including strict triangular and null cases."""
from fractions import Fraction as F
from random import Random
from robust_report import PACK, SETTINGS, replay, read, report
from robust_score import evaluate


def check():
    assert len(PACK)==10
    rng = Random(202612)
    # At r=1/512 and L=1, the first three centres are separated by 2r.
    # Their target gaps are 2r, 2r and 4r. The fourth is isolated.
    triangle = ([F(i,256) for i in (0,1,2,256)], [F(i,256) for i in (0,1,2,2)])
    a = [triangle] + [([F(rng.randrange(33),32) for _ in range(4)],
                       [F(rng.randrange(-32,33),32) for _ in range(4)]) for _ in range(24)]
    for dataset in (a, [triangle], [([F(0)]*4,[F(0)]*4)]):
        results = evaluate(dataset)
        alt = replay([list(zip(x,y)) for x,y in dataset])
        assert alt == results
        header = 'radius slope joint positive step order diagonal triangle_count triangle_excess'
        raw = '\n'.join([header]+[' '.join(map(str,(*key,*results[key]))) for key in SETTINGS])
        assert read(raw)==results
        if dataset==[triangle]:
            assert results[F(1,512),1][-2:]==(1,F(1,2048))
            assert 'stronger on 1 of 512' in report(raw)
        if len(dataset)==1 and dataset!=[triangle]:
            assert 'never exceeded' in report(raw)
        for bad in (raw+'\nextra',raw.replace('1/512','1/511'),raw.replace('0 64 ','0 7 ')):
            try:
                read(bad)
            except ValueError:
                continue
            raise AssertionError('changed design accepted')
    print('PASS independent packing enumerator, triangular excess, zero case and archive controls')


if __name__ == '__main__':
    check()
