"""Audit all reported levels and retain the earlier unrestricted failure."""
from math import hypot, isfinite, pi
from pathlib import Path


def require(ok):
    if not ok:
        raise ValueError('invalid tilt archive')


def read(raw):
    lines = raw.strip().splitlines()
    require(lines and lines[0].split() ==
            'width intervals samples B largest x y z polygon upper verdict'.split())
    rows = {5: [], 0: []}
    for line in lines[1:]:
        w,n,count,b,observed,x,y,z,check,upper,tag = line.split()
        w,n,count = map(int,(w,n,count))
        b,observed,x,y,z,check,upper = map(float,(b,observed,x,y,z,check,upper))
        require(w in rows and not (w == 5 and rows[0]))
        prev = rows[w]
        require(n == 16 * 2**len(prev) and n <= 512)
        require(1+4*16**2 <= count <= 1+4*n*n)
        require(isfinite(b) and b >= 0 and z >= 0 and abs(hypot(x,y,z)-1) <= 1e-13)
        require(abs(observed-check) <= 1e-13 and isfinite(upper))
        require(upper >= observed+1e-13-1e-17)
        local = observed + 1e-13 + 5*b*(pi/(2*n))**2/8
        if prev:
            pn,pc,pb,po,_,pu,pt = prev[-1]
            require(pt == 'unresolved' and pb == b and b > 0)
            require(count > pc and observed >= po)
            require(upper <= max(local, -1e-12)+1e-17)
        else:
            require(count == 1025 and abs(upper-local) < 1e-16)
        require((tag == 'witness') == (observed-1e-13 > 1e-12))
        require((tag == 'witness') == (check-1e-13 > 1e-12))
        require((tag == 'win') == (upper < -1e-12))
        require(tag in ('win','witness','unresolved'))
        prev.append((n,count,b,observed,(x,y,z),upper,tag))
    for group in rows.values():
        require(group and (group[-1][-1] != 'unresolved' or group[-1][0] == 512 or group[-1][2] == 0))
    return rows


def report(raw):
    groups = read(raw)
    conclusions = {
        'win': 'The numerical upper limit favoured Area over the entire restricted domain.',
        'witness': 'At least one upward axis gave a larger error for Area.',
        'unresolved': 'The interpolation bounds left the restricted comparison unresolved.'}
    lines = ['# Does a tilted lighting hemisphere change the result?', '',
             '**5 mm footprint.** '+conclusions[groups[5][-1][-1]], '',
             '**Centre sample.** '+conclusions[groups[0][-1][-1]], '',
             'We restricted the hemisphere axis to the equator and above after the [earlier six-axis diagnostic](HorizonResults.md) showed that the downward case reversed the 5 mm ranking. That failure over unrestricted axes stands. A tilted hemisphere still admits some lamps below the tangent plane. The new domain restricts the axis of a distribution of lamps, not each individual lamp.', '',
             'The [plan](TiltPlan.md) fixed the analytic stamp, eight-second replay and original texture placement. Original and Area each take 672 bytes. Area changes only selector indices. The gap is Area minus Original in the mean squared error of the diffuse response to the stamp, averaged over 165 centres with a shared lamp. A negative value favours Area.', '',
             '## Sampled directions and the space between them', '',
             'The largest sampled gap and the upper limit are multiplied by a million. B is the unscaled sum of coefficient lengths. Each level uses four times as many azimuth intervals as polar intervals. Samples include previously evaluated directions. The reported upper limit retains earlier bounds on cells skipped during refinement.', '',
             '| Width | Polar intervals | Samples | B | Largest sampled | Axis (x, y, z) | Upper limit | Decision |',
             '|---|---:|---:|---:|---:|---|---:|---|']
    for width, rows in groups.items():
        for n,count,b,peak,axis,upper,verdict in rows:
            h = ', '.join(format(t,'.6f') for t in axis)
            lines.append(f'| {width} mm | {n} | {count} | {b:.7g} | {peak*1e6:.8g} | ({h}) | {upper*1e6:.8g} | {verdict} |')
    lines.extend(['', 'A win requires the upper limit below −10⁻¹² before scaling. A witness requires a sampled value above 10⁻¹² after subtracting the numerical allowance. A positive upper limit alone cannot establish a reversal.', '',
                  '## Independent check', '',
                  'At every level the [scoring program](tilt_score.py) checked the direction with the largest sampled gap by integrating spherical polygons separately for each footprint. The [archive](tilt.txt) preserves both answers. The 10⁻¹³ allowance is a numerical safeguard. It does not certify floating-point rounding. The results apply to one synthetic patch and a clamped diffuse lighting law. They cannot establish performance under gloss, occlusion or camera movement.'])
    return '\n'.join(lines)+'\n'


if __name__ == '__main__':
    print(report(Path(__file__).with_name('tilt.txt').read_text()), end='')
