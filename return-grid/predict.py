"""Freeze the interpolation from saves and query times alone."""
from fractions import Fraction as F
from pathlib import Path
import sys

from centre import required, reconstruct

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'traffic'))
import measure

ANCHORS = (0,10,20,30,40)
QUERIES = (1,5,15,25,35)
HEADER = 'plot precision shape d_L R_L midpoints pass lower_L centre_L upper_L'


def expand(bands, d):
    return {t:(lo-d,hi+d) for t,(lo,hi) in bands.items()}


def predict(anchors, queries, convex):
    d,_ = required(anchors, anchors, convex)
    fixed = expand(anchors,d)
    limits,r,path,ok = reconstruct(fixed,queries,convex)
    return d,r,ok,limits,path


def cases(records):
    for name,row in records:
        queries = QUERIES[:-1] if name == 'HSM' else QUERIES
        assert set(row) == set(ANCHORS+queries)
        for precision in ('rounded','printed'):
            anchors = {t:measure.interval(row[t],precision=='rounded') for t in ANCHORS}
            for shape in ('convex','monotone'):
                key = (name,precision,shape)
                yield key,anchors,predict(anchors,queries,shape=='convex')


def format_table(records):
    lines = [HEADER]
    for key,_,(d,r,ok,limits,path) in cases(records):
        for t,(a,b) in limits.items():
            fields = (*key,d,r,'yes' if ok else 'no',t,a,path[t],b)
            lines.append(' '.join(map(str,fields)))
    return '\n'.join(lines)+'\n'


def fit_archive():
    fits = {}
    for line in (HERE.parent/'traffic'/'results.txt').read_text().splitlines()[1:]:
        if line.startswith('hidden '):
            continue
        plot,precision,grid,shape,_,d,_ = line.split()
        fits[plot,precision,shape,grid] = F(d)
    return fits


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print(format_table(measure.read()),end='')
