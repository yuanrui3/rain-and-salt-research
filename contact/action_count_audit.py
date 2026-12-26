"""Recompute widths and paired summaries from the published integers."""
from pathlib import Path
from itertools import product


def bits(c):
    assert 1<=c<=5559936
    return next(i for i in range(24) if 2**i>=c)


def verify(text):
    rows = [r.strip('|').replace(' ','').split('|') for r in text.splitlines()
            if r.startswith(('| neural |','| analytic |','| base |'))]
    assert len(rows)==204
    for k,key in enumerate(product(('neural','analytic','base'),('8','12'),('0','1'))):
        totals = [0]*4
        group = rows[12+k*16:28+k*16]
        for i,row in enumerate(group):
            assert row[:4]==[*key,str(i)]
            a,b,x,y = map(int,row[4:])
            assert x==bits(a) and y==bits(b) and a<=b
            if k%2:
                previous = rows[12+(k-1)*16+i]
                assert int(previous[4])<=a and int(previous[5])<=b
            totals[0] += a!=b
            totals[1] += x!=y
            totals[2] += a>4194304
            totals[3] += b>4194304
        assert rows[k]==[*key,*map(str,totals)]
        if k==0:
            word = 'missed' if totals[1]<9 else 'met'
            assert f'h = 0 {word} the criterion ({totals[1]} of 16 sites required more bits)' in text


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify(Path(__file__).with_name('ActionCountResults.md').read_text())
    print('All 192 class pairs, widths, summaries and decision verified.')
