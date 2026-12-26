"""Independent post-study check at each printed two-target extremum."""
from pathlib import Path
from math import asin,dist,sin
from functools import lru_cache
import sys
from check_display_report import rows

root = Path(__file__).resolve().parents[1]
sys.path.extend(str(root/name) for name in ('shading-floor','finite-save','normal-geometry',
                                             'forecast-branch','heat-replay'))
from bisect_witness import raw_trace
from reconstruction import evaluator,symbol
from field_check import validate


@lru_cache(None)
def sample(m,seconds):
    raw = raw_trace(m,seconds)
    trace = list(dict.fromkeys(symbol(*v) for v in raw))
    return trace,validate(raw,symbol,evaluator)


def check(text):
    lines = rows(text)
    peaks = {(r[0],r[1]):float(r[2]) for r in lines[:8]}
    assert len(peaks)==8 and len(lines)==14
    for name,temp,cut,time,site,x,y in lines[8:]:
        trace,paths = sample(-int(temp),int(time))
        a,b = (tuple(map(int,pair[1:-1].split(','))) for pair in (x,y))
        assert (a,b) in zip(trace,trace[1:])
        c = int(name=='Roughness')
        for field in paths:
            def gap(i):
                if c:
                    return abs(field[a][1][i]-field[b][1][i])/2
                chord = dist(field[a][0][i],field[b][0][i])
                return 2*sin(asin(chord/2)/2)
            actual = gap(int(site))
            assert abs(actual-peaks[name,temp])<=1.5e-12
            assert abs(actual-max(map(gap,range(16))))<=1e-12
    print('PASS all six displayed witnesses from independent clock-specific support')


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
