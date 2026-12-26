"""Paired comparisons against the signed three-byte baseline."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import numpy as np
from two_channel import measure


def delta(b,c,z):
    assert c[0]<=b[0] and c[1]>=b[1] and c[3]>=b[3]-1e-11
    assert abs(c[4])<=1e-11
    return (c[2]-b[2],c[3]-b[3],c[0]-b[0],c[1]-b[1],z,c[5],c[6])


def count(rows,limit):
    assert len(rows)==16
    flags = [(r[0]<=limit,r[1]<=limit) for r in rows]
    return (sum(a for a,b in flags),sum(b for a,b in flags),
            sum(a and b for a,b in flags))


def collect():
    import normal_cells_score as previous
    from joint_score import tables
    out = StringIO()
    with redirect_stdout(out):
        previous.report()
    assert out.getvalue()==Path(__file__).with_name('NormalCellsResults.md').read_text()
    grids = {}
    for mode in ('neural','analytic'):
        original,other = tables(mode)
        for records in (original,other):
            normals = records[:,:,:3]
            if (not np.isfinite(normals).all() or np.min(normals[:,:,2])<0
                    or np.max(np.abs(np.linalg.norm(normals,axis=2)-1))>1e-12):
                raise ValueError('Ineligible direction grid')
        grids[mode] = original[:,:,:3]
    result = {}
    for mode,grid in grids.items():
        baseline = previous.score(mode)['B']
        result[mode] = [delta(b,measure(site),float(min(site[:,2])))
                        for b,site in zip(baseline,grid,strict=True)]
    return result


def report(data):
    print('# Reconstructing the third component\n')
    print('The [protocol](TwoChannelPlan.md) compares C (512 bytes per site) with B '
          '(768 bytes) for 256 densely stored directions. These counts exclude '
          'roughness, decoding, padding and block compression. All angles below '
          'are in milliradians. Counts use unrounded values.\n')
    print('| Decoder | Allowed increase | Reconstruction passes | Hidden angle passes | Both out of 16 |')
    print('|---|---:|---:|---:|---:|')
    for mode in ('neural','analytic'):
        for limit in (1e-4,1e-10):
            a,b,n = count(data[mode],limit)
            print(f'| {mode} | {1000*limit:.7f} | {a} | {b} | {n} |')
    n = count(data['neural'],1e-4)[2]
    outcome = 'met' if n>=15 else 'missed'
    print(f'\nC {outcome} the primary criterion ({n} of 16 neural sites). '
          'This synthetic comparison does not establish perceptual equivalence.\n')
    print('The first four numeric columns after site are C minus B. '
          'Rim and overshoot counts refer to C before projection. Sites start at zero.\n')
    print('| Decoder | Site | Peak error change | Hidden angle change | Code change | Shared pair change | Minimum z | Rim | Overshoot |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for mode in ('neural','analytic'):
        for i,(e,h,k,p,z,over,rim) in enumerate(data[mode]):
            print(f'| {mode} | {i} | {1000*e:+.6f} | {1000*h:+.6f} | {k:+d} | '
                  f'{p:+d} | {z:.12f} | {rim} | {over} |')
    print('\nRun `python contact/two_channel_score.py` and `python contact/two_channel_audit.py` from the repository root.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(collect())
