"""Check reported fractions, compulsory pairs and ties from the group histogram."""
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read():
    blocks = []
    for row in (HERE/'groups.txt').read_text().splitlines()[1:]:
        count,n,k,a,b,c,d,e,f = map(int,row.split())
        levels = [(a,b),(c,d),(e,f),(comb(n,2),3*comb(n,4))]
        blocks.extend([(n,k,levels)]*count)
    return blocks


def reduce(blocks, level):
    ways = [1]+[0]*5
    fixed = 1
    for _,k,levels in blocks:
        one,two = levels[level]
        fixed *= (1,one,two)[k]
        for i in range(5,0,-1):
            ways[i] += one*ways[i-1]
            if i >= 2:
                ways[i] += two*ways[i-2]
    return ways[1], ways[5], fixed


def check():
    blocks = read()
    assert len(blocks) == 127
    selected = Counter((n,k,levels[0][0],levels[1][0]) for n,k,levels in blocks if k)
    assert selected == {(2,1,0,1):1, (2,1,1,1):3, (3,1,3,3):1}
    edges,total,within = zip(*(reduce(blocks,i) for i in range(4)),strict=True)
    assert edges == (83,84,230,233)
    assert within == (0,3,3,3)
    expected = (HERE/'results.txt').read_text().splitlines()[1:]
    report = (HERE/'Results.md').read_text()
    for label,row,(a,b,c,d) in zip(('total','within'),expected,(total,within),strict=True):
        key,*values = row.split()
        assert key == label
        assert list(map(int,values[:5])) == [a,b-a,d-b,c,d]
        assert list(map(Fraction,values[5:])) == [Fraction(b,d),Fraction(c,d)]
        assert f'| {a:,} | {b-a:,} | {d-b:,} | {d:,} |' in report
    for value in total[1:3]:
        phrase = f'{value:,} of {total[-1]:,} ({100*value/total[-1]:.4f}%)'
        assert phrase in report
    assert 'All three partitions in the narrower set tied' in report
    paper = HERE.parent/'PAPER.md'
    if not paper.exists():
        paper = HERE.parent/'Manuscript.md'
    assert 'all three possible partitions tied' in paper.read_text()
    print('PASS choice counts, five-pair totals, rank ties and manuscript claims')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    check()
