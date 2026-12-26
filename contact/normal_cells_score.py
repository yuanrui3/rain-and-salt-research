"""Paired direction errors and hidden changes on the frozen grid."""
from statistics import median
from math import atan, sqrt
import numpy as np
from normal_cells import measure

TOL = 1e-10


def compare(a,b):
    assert len(a)==len(b)==16
    pairs = [(x[2]-y[2]>TOL, y[3]-x[3]<=TOL) for x,y in zip(a,b)]
    return sum(i for i,j in pairs),sum(j for i,j in pairs),sum(i and j for i,j in pairs)


def summarize(rows):
    assert len(rows)==16
    groups,pairs,errors,hidden,initial = zip(*rows)
    def span(seq):
        return ' / '.join(f'{x*1000:.6f}' for x in (min(seq),median(seq),max(seq)))
    zero = f'{1000*min(initial):.6f} / {1000*max(initial):.6f}'
    return (f'{span(errors)} | {span(hidden)} | {zero} | {sum(groups)} | '
            f'{sum(pairs)} | {groups.count(1)}')


def score(mode):
    from joint_score import tables
    original,other = tables(mode)
    for records in (original,other):
        assert records.shape==(16,256,4) and np.isfinite(records).all()
        assert np.all(np.abs(records[:,:,:3])<=1)
        assert np.all((records[:,:,3]>=0)&(records[:,:,3]<=1))
        assert np.max(np.abs(records[:,0,:3]-[0,0,1]))<=1e-12
    assert np.max(np.abs(original-other))<=1e-12
    results = {}
    for key in ('A','B'):
        rows = [measure(record[:,:3],key) for record in original]
        if key=='A':
            assert sum(r[0]==1 for r in rows)==1
        expected = atan(sqrt(2)/255) if key=='A' else 0
        assert all(abs(r[4]-expected)<1e-11 for r in rows)
        assert all(r[3]<=2*r[2]+1e-11 for r in rows)
        results[key] = rows
    return results


def report():
    print('# Angular errors within stored normal codes\n')
    print('The [protocol](NormalCellsPlan.md) compares A (256 levels) with B '
          '(255 levels including zero). Angles are in milliradians. For each site '
          'we take the largest reconstruction error and the widest angle between '
          'inputs sharing a code. Each triple gives the minimum, median and maximum '
          'of those site values. The zero-input column gives the range.\n')
    print('| Decoder | Encoding | Reconstruction | Hidden angle | Zero input | Triples across sites | Pairs sharing a code | Constant sites |')
    print('|---|---|---|---|---|---:|---:|---:|')
    decisions = {}
    for mode in ('neural','analytic'):
        data = score(mode)
        for key in ('A','B'):
            print(f'| {mode} | {key} | {summarize(data[key])} |')
        decisions[mode] = compare(data['A'],data['B'])
    print('\nEach count below is out of 16 sites. The comparison uses the prespecified '
          'tolerance before rounding.\n')
    print('| Decoder | Lower reconstruction error with B | Hidden angle no worse with B | Both |')
    print('|---|---:|---:|---:|')
    for mode,(lower,stable,both) in decisions.items():
        print(f'| {mode} | {lower} | {stable} | {both} |')
    n = decisions['neural'][2]
    passed = 'met' if n>=9 else 'missed'
    print(f'\nB {passed} the primary criterion ({n} of 16 neural sites). '
          'The comparison uses synthetic directions and does not measure perceptual quality.')
    print('\nRun `python contact/normal_cells_score.py` and then `python contact/normal_cells_audit.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report()
