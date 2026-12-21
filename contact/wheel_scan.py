"""Two-pass track geometry from reported settings and synthetic filter controls."""
from math import atan, cos, degrees, fsum, isclose, pi, sin, tau


def response(count, spacing, length):
    """Gain for a centered odd-length box at one spatial frequency."""
    if type(count)!=int or count<1 or count%2==0 or not length>0 or not spacing>=0:
        raise ValueError('expected positive odd size, nonnegative spacing and positive period')
    # Each tap differs by a whole number of cycles at integer ratios.
    ratio = spacing/length
    u = pi*(ratio-round(ratio))
    if u==0:
        return 1.
    return sin(count*u)/(count*sin(u))


def lag(x, delay, wheel, scan):
    return delay + x/scan - x/wheel


def checks(length):
    count = 0
    for n in (3,15,51):
        for ratio in (1/97,1/67,1/30,1/15,1/12,1/8):
            dx = ratio*length
            gain = response(n,dx,length)
            for i in range(17):
                phase = tau*i/17
                rows = [phase+tau*k*dx/length for k in range(-n//2+1,n//2+1)]
                assert len(rows)==n
                for fn in (sin,cos):
                    direct = fsum(map(fn,rows))/n
                    assert isclose(direct,gain*fn(phase),rel_tol=0,abs_tol=2e-14)
                    count += 1
    assert abs(response(15,length/15,length))<1e-14
    assert response(15,length/12,length)<0
    assert lag(800.,90.,16.,16.)==lag(0.,90.,16.,16.)
    assert lag(800.,90.,16.,32.)==65.
    assert lag(800.,90.,16.,8.)==140.
    assert isclose(sum(16*tau/(14*.2) for _ in range(14)),16*tau/.2)
    return count


def main():
    advance = 16*tau/(14*.2)
    reported = 35.04
    delta = 10*(advance-reported)
    phase = 360*delta/reported
    assert isclose(phase, 360*(10*advance/reported-10),abs_tol=1e-11)
    print('nominal_advance_mm reported_pitch_mm offset_ten_mm phase_degrees')
    print(f'{advance:.6f} {reported:.2f} {delta:.6f} {phase:.6f}')
    print('centered_samples spacing_mm signed_gain peak_tilt_degrees')
    for dx in (0.,.5,1.,reported/15,reported/12):
        gain = response(15,dx,reported)
        if abs(gain)<1e-14:
            gain = 0.
        tilt = degrees(atan(abs(gain)*tau/reported))
        print(f'15 {dx:.6f} {gain:.6f} {tilt:.6f}')
    print('direct_filter_checks',checks(reported))


if __name__=='__main__':
    main()
