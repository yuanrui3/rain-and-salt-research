"""Fixed constructed save and restart, with independent phase checks."""
from math import ceil,exp,expm1,floor
from pathlib import Path
import sys
import numpy as np
from restart import warm,crossing,first,lower_bound
from state_replay import quantize,support

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'transition'))
sys.path.insert(0,str(ROOT/'shelter'))
import cell
import check as surface

B = 41652/104650
COLD = -5243/8500
ORDERS = ('Mild then strong','Strong then mild','Reset')
TIMES = np.arange(721)*10


def event(air,duration):
    return [0,.5,duration,air,1,0,0,0,0,80,0]


def bracket():
    lo,hi = 0.,1.25
    for _ in range(55):
        mid = (lo+hi)/2
        t = mid/1.25
        if 510*t*t*(3-2*t)<1:
            lo = mid
        else:
            hi = mid
    assert hi-lo<1e-15
    return lo,hi


def scalar_codes(h,r):
    depth = max(-h,0.)
    def step(x):
        t = min(x,1.)
        return 3*t*t-2*t*t*t
    frost = .85*r*step(depth/1.6)
    return (floor(255*step(depth/1.25)+.5),floor(255*min(1.,depth/10)+.5),
            floor(255*frost+.5),floor(65535*frost+.5))


def analytic(h):
    onset = crossing(h,COLD,B,0.)
    for t in TIMES/3600:
        if t<onset:
            yield (h-COLD/B)*exp(-B*t)+COLD/B,0.
        else:
            yield COLD*(t-onset),-.8*expm1(-.23*(t-onset))


def stepped(h):
    r = 0.
    yield h,r
    for _ in TIMES[1:]:
        h += COLD/360
        if h>0:
            h /= 1+B/360
        r = r+(.8-r)*(.23/360) if h<0 else 0.
        yield h,r


def checked(q):
    raw = surface.packed(q)
    depth = surface.mm(q)
    f = .85*q[:,1]*surface.smooth(depth/1.6)
    codes = np.column_stack((raw,[quantize(x,2) for x in f]))
    np.testing.assert_array_equal(codes,[scalar_codes(*row) for row in q])
    gate = surface.smooth((raw[:,0]/255.-.04)/.90)
    np.testing.assert_allclose(gate,[support(int(j)) for j in raw[:,0]],atol=1e-12,rtol=0)
    assert not codes[0].any() and gate[0]==0 and f[0]==0
    times = first(q[:,0]<0),first(codes[:,0]>0),first(gate>0)
    return codes,times


def replay(seconds):
    a,b,d,k = cell.rates(np.array([event(t,3600) for t in (3,8,-3)]))
    np.testing.assert_allclose(a,[1357/8500,6857/8500,COLD],rtol=0,atol=1e-14)
    np.testing.assert_allclose(b,B,rtol=0,atol=1e-14)
    np.testing.assert_allclose(d,[0.,0.,.8],rtol=0,atol=1e-14)
    assert a[1]>a[0]>0 and abs(k[2]-.23)<1e-14
    state = np.zeros((2,2))
    for order in ((3,8),(8,3)):
        state = cell.advance(state,np.array([event(t,3600) for t in order]),seconds)
        assert (state[:,0]>0).all() and not state[:,1].any()
    decay = exp(-B) if seconds==0 else (1+B/360)**(-360)
    low,high = 1357/8500,6857/8500
    expected = [warm(warm(0,x,B,decay),y,B,decay) for x,y in ((low,high),(high,low))]
    np.testing.assert_allclose(state[:,0],expected,rtol=0,atol=1e-10)
    assert abs(state[0,0]-state[1,0]-(1-decay)**2*(high-low)/B)<1e-10
    # Execute both reset copies and both full-state paths at identical clocks.
    saved = np.vstack((state,np.zeros_like(state)))
    events = np.array([event(-3,t) for t in TIMES])
    paths = [cell.advance(np.tile(row,(len(TIMES),1)),events,seconds) for row in saved]
    np.testing.assert_array_equal(paths[2],paths[3])
    records = []
    for path,h in zip(paths,expected+[0.,0.],strict=True):
        verify = np.array(list(analytic(h) if seconds==0 else stepped(h)))
        np.testing.assert_allclose(path,verify,rtol=0,atol=1e-10)
        codes,times = checked(path)
        np.testing.assert_array_equal(codes,[scalar_codes(*row) for row in verify])
        exact = None
        if seconds==0:
            left,right = [3600*crossing(h,COLD,B,x) for x in bracket()]
            assert ceil(left/10)==ceil(right/10)
            assert times[1]==(10*ceil(right/10) if right<=7200 else None)
            exact = 3600*crossing(h,COLD,B,0.),(left+right)/2
        records.append((path,codes,times,exact))
    return records[:3]


def difference(x,y):
    return x-y if x is not None and y is not None else None


def report(results):
    def line(*values):
        print('| '+' | '.join('censored' if v is None else str(v) for v in values)+' |')
    print('# Identical shading records and delayed ice formation\n')
    print('The [construction](RestartPlan.md) starts both histories at zero heat. '
          'Mild and strong denote one hour each at 3 and 8 °C. The reset control '
          'discards both warm hours at the save. All event times are seconds after saving.\n')
    for label,records in results:
        print(f'## {label}\n')
        print('| History | Heat (mm equivalent) | Rime | Coverage | Thickness | Frost 8 | Frost 16 |')
        print('|---|---:|---:|---:|---:|---:|---:|')
        for name,(path,codes,_,_) in zip(ORDERS,records,strict=True):
            line(name,*(f'{v:.9f}' for v in path[0]),*codes[0])
        if records[0][3] is not None:
            print('\n| History | Zero heat | Coverage threshold |')
            print('|---|---:|---:|')
            for name,record in zip(ORDERS,records,strict=True):
                line(name,*(f'{v:.9f}' for v in record[3]))
        print('\n| History | First ice | First coverage byte | First mask | Reset error ice | Reset error byte | Reset error mask |')
        print('|---|---:|---:|---:|---:|---:|---:|')
        for name,record in zip(ORDERS,records,strict=True):
            line(name,*record[2],*(difference(x,y) for x,y in zip(records[2][2],record[2],strict=True)))
        count = int(np.count_nonzero(records[0][1][:,0]!=records[1][1][:,0]))
        x,y = (r[2][1] for r in records[:2])
        gap = difference(x,y)
        print(f'\nCoverage bytes differed at {count} of 721 observations.')
        if gap is None:
            print('The primary crossing was censored. No timing bound is reported.\n')
        else:
            print(f'The first history crossed {gap} seconds later than the second. '
                  f'The worst absolute timing error for a common prediction is at least {lower_bound(x,y):g} seconds. '
                  f'The separation test {"passed" if abs(gap)>=10 else "failed"}.\n')
    print('The source byte and the final coverage mask have separate thresholds. '
          'Neither establishes visibility. This synthetic model does not predict natural ice.\n')
    print('Run `python normal-geometry/restart_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report([('Continuous solver',replay(0)),('Ten-second solver',replay(10))])
