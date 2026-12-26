"""Verify the joint report against the preceding individual archive counts."""
from itertools import product
from pathlib import Path


def verify(text,prior):
    def rows(s,n):
        return [r.strip('|').replace(' ','').split('|') for r in s.splitlines()
                if r.startswith(('| neural |','| analytic |','| base |')) and r.count('|')==n+1]
    old,new = rows(prior,8),rows(text,10)
    assert len(old)==192 and len(new)==12
    def check(value,bits):
        assert bits>=0 and value<=2**bits and (bits==0 or 2**(bits-1)<value)
    for i,key in enumerate(product(('neural','analytic','base'),('8','12'),('0','1'))):
        row = new[i]
        assert row[:3]==list(key)
        top,c,w,d,g,p,s = map(int,row[3:])
        assert c+d==5559936 and d>=0 and top<=c
        assert g==c-int(new[i-i%2][4]) and g>=0
        check(c,w)
        sizes = []
        separate = 0
        volume = 1
        for j,r in enumerate(old[16*i:16*i+16]):
            assert r[:4]==[*key,str(j)]
            size = int(r[5])
            sizes.append(size)
            volume *= size
            separate += int(r[7])
        assert max(sizes)==top and s==separate and c<=volume
        check(volume,p)
        if i==0:
            word = 'met' if top<=2**22 and w==23 else 'missed'
            assert f'horizon zero {word} the width criterion' in text


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    root = Path(__file__).parent
    verify((root/'SharedArchiveResults.md').read_text(),(root/'ActionCountResults.md').read_text())
    print('All 12 summaries checked against 192 individual counts.')
