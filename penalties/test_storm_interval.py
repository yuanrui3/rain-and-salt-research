"""Independent small integer and manuscript checks for paired timing errors."""
from itertools import product
from pathlib import Path
import numpy as np
from storm_interval import calculate, compare, sign, TOL

HERE = Path(__file__).resolve().parent
LABELS = dict(main='Lower weight',scaled='Scaled control',coarse='Coarse solver')


def fixtures():
    # Distinct positive heat is clamped to zero ice. All values in mm.
    cases = list(product(range(-2,3),repeat=6))
    raw = np.zeros((len(cases),6,2))
    raw[:,:,0] = cases
    got = calculate(raw[:,:4],raw[:,4:])
    expected = []
    for case in cases:
        w,d,x,y,p,q = [max(-a,0) for a in case]
        a,b = (w-p)-(d-q), (x-p)-(y-q)
        gap = min(abs(a),abs(b)) if a*b>0 else 0
        expected.append([abs(a-b),gap,(abs(a)+abs(b))/2,abs(a),abs(b)])
    np.testing.assert_array_equal(got,expected)
    rev = got[::-1]
    cells,shifts = compare(got,rev)
    assert set(cells)==set(range(9))
    np.testing.assert_array_equal(cells,8-cells[::-1])
    np.testing.assert_allclose(shifts[:4],0,atol=1e-12)
    np.testing.assert_array_equal(sign(np.array([-2,-1,0,1,2])*TOL),[-1,0,0,0,1])


def verify(archive,report,paper):
    data = [r.split() for r in archive.splitlines()]
    assert len(data)==12 and data[0][1]=='164'
    assert data[9:]==[['changed',k,'0'] for k in LABELS]
    for i,(ref,name) in enumerate(product(('10s','2s'),LABELS)):
        row = data[3+i]
        assert len(row)==18 and row[:2]==[ref,name]
        counts = list(map(int,row[2:11]))
        assert min(counts)>=0 and sum(counts)==164
        assert row[2:11]==data[3+i%3][2:11]
        groups = [' / '.join(row[j:j+3]) for j in (2,5,8)]
        assert report.count('| '+' | '.join([LABELS[name],*groups])+' |')==1
        assert report.count('| '+' | '.join([ref,LABELS[name],*row[11:]])+' |')==1
        rms,half,gap,mean,less,tie,more = map(float,row[11:])
        assert abs(half+gap-mean)<2e-8 and abs(less+tie+more-mean)<2.1e-8
        if name=='main':
            assert counts==[36,0,31,0,53,0,14,0,30]
            assert rms<0 and half<0<gap and less<0<mean<more
            assert f'fell by {-half:.6f} µm' in report
            assert f'rose by {gap:.6f} µm' in report
            assert f'increase was {mean:.6f} µm' in report
    for phrase in ('31 of 164 storm pairs','Another 36 pairs','67 steadier pairs','44 pairs with more drift','remaining 53 tied'):
        assert report.count(phrase)==1
    for phrase in ('Of the 67 pairs with less thickness drift','36 had smaller errors and 31 had larger errors',
                   'The other 53 pairs tied on both measures.'):
        assert paper.count(phrase)==1


if __name__=='__main__':
    fixtures()
    verify((HERE/'storm_interval.txt').read_text(),(HERE/'StormInterval.md').read_text(),(HERE.parent/'PAPER.md').read_text())
    print('PASS 15625 integer fixtures, all nine cells, six reported comparisons')
