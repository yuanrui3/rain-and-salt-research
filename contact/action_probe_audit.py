"""Check report arithmetic and site identifiers without importing the scorer."""
from pathlib import Path
from itertools import product


def verify(text):
    lines = [line.strip('|').replace(' ','').split('|') for line in text.splitlines()
             if line.startswith(('| neural |','| analytic |','| base |'))]
    assert len(lines)==102
    def triple(values):
        v = sorted(values)
        return f'{v[0]}/{(v[7]+v[8])/2:.1f}/{v[-1]}'
    for i,(mode,bits) in enumerate(product(('neural','analytic','base'),('8','12'))):
        group = lines[6+16*i:22+16*i]
        for j,row in enumerate(group):
            assert row[:3]==[mode,bits,str(j)]
            a,b,c = map(int,row[3:])
            assert 0<=a<=254 and 0<=b<=254 and b-a==c
        cols = [[int(r[k]) for r in group] for k in (3,4,5)]
        neg = len([d for d in cols[2] if d<0])
        pos = len([d for d in cols[2] if d>0])
        ties = 16-neg-pos
        assert lines[i]==[mode,bits,str(neg),str(ties),str(pos),*map(triple,cols)]
        if i==0:
            verdict = 'missed' if ties<9 else 'met'
            assert f'predict S {verdict} the eight-bit neural criterion ({ties} exact matches out of 16)' in text


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify(Path(__file__).with_name('ActionProbeResults.md').read_text())
    print('All 96 site rows, paired summaries and decision verified.')
