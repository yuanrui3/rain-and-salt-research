"""Exercise exact cutoffs through the existing score and report functions."""
from fractions import Fraction as F
from itertools import product
from measure import ANGLES, BANDS, VIEWS, ORDERS, bounds, summarize


def fixture():
    lines = ['Synthetic sweeps']
    for s,w,v in product(('S1','S2','S3'),BANDS,VIEWS):
        prefix = f'{s} {w} {v}'
        if s=='S3' and v==30:
            lines.append(prefix+' missing_0')
            continue
        # A single drop from 1+d to 1-d gives relative radius d.
        d = F({30:10,45:20,60:50,70:0}[v]+int(w!=700),1000)
        rows = [(angle,1+d if angle<90 else 1-d) for angle in ANGLES]
        fields = []
        for direction in ORDERS:
            for relative in (False,True):
                loss,pairs = bounds(rows,direction,relative)
                assert loss==(0 if direction=='decreasing' else d)
                fields.extend((str(loss),pairs))
        lines.append(prefix+' ok '+' '.join(fields))
    return lines


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    lines = fixture()
    report = summarize('\n'.join([lines[0]]+lines[:0:-1]))
    assert report==summarize('\n'.join(lines))
    for row in report.splitlines()[1:]:
        band,s,*values = row.split()
        total,missing = {'S1':(4,0),'S2':(4,0),'S3':(3,1),'all':(11,1)}[s]
        n = 3 if s=='all' else 1
        cuts = (2*n,n,0) if band=='700' else (3*n-missing,2*n,n)
        assert tuple(map(int,values))==(total,missing,*cuts)
    try:
        summarize('\n'.join(lines[:-1]+[lines[1]]))
    except AssertionError:
        pass
    else:
        raise AssertionError('accepted duplicate with unchanged row count')
    print('PASS exact ties, infrared separation, missing entries and duplicate row')
