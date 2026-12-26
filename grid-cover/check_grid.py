"""Arithmetic and consistency checks for the human-readable grid report."""
from fractions import Fraction
from pathlib import Path
import re


def parse_tables(text):
    for block in re.findall(r'(?m)(?:^\|.*\|\n)+',text):
        yield [[v.strip().replace(',','') for v in r.strip('|').split('|')]
               for r in block.splitlines()[2:]]


def check(text,budget=45247,minima=None,n=243032):
    if minima is None:
        minima = {1:51574,2:27217}
    summary,edges,*failures = parse_tables(text)
    p = re.search(r'bound on path width is ([0-9/]+).*?bound is (\d+)\.',text)
    spacing = Fraction(p.group(1))
    level = int(p.group(2))
    assert level>=2 and Fraction(1,2**level-1)<spacing<=Fraction(1,2**(level-1)-1)
    assert 0<spacing<=Fraction(1,n)
    edge_cost = {}
    for line in edges:
        r,base,count,gap = map(int,line)
        assert base==minima[r] and 0<=gap==count-base and count<=n
        edge_cost[r] = count
    assert set(edge_cost)==set(minima) and len(edges)==len(minima)
    assert edge_cost[1]>=edge_cost[2]
    blocked = set()
    options = []
    info = {}
    for radius,bits,hits,missed,count,cost,verdict in summary:
        r,b,hit,missing = map(int,(radius,bits,hits,missed))
        assert 0<=hit<n and max(0,n-2**b)<=missing<n
        if b>=level:
            assert missing==0
        if verdict=='Impossible cell':
            assert count==cost=='—'
            blocked.add((r,b))
            value = None
            assert hit or missing
        else:
            value = int(count)
            assert minima[r]<=value<=min(2**b,n-missing)
            assert int(cost)==(2*value-1)*(b//8)
            assert verdict==('Fits' if value<=budget else 'Over budget')
            if not hit:
                assert value>=edge_cost[r]
                if not missing:
                    assert value==edge_cost[r]
            if r==2 and value<=budget:
                options.append((int(cost),b))
        info[r,b] = hit,missing,value
    assert len(summary)==len(info)==8
    for b in (16,24,32,48):
        one,two = info[1,b],info[2,b]
        assert one[:2]==two[:2]
        if one[2] is not None:
            assert two[2] is not None and two[2]<=one[2]
    assert len(failures)==int(bool(blocked))
    if failures:
        for row in failures[0]:
            r,b,k,a,z,l,h = map(int,row[:7])
            assert 0<k<2**b and 0<=a<=z<n
            assert 0<=l<=z and a<=h<n
            assert row[7]!='—' and row[8]!='—'
            u,v = map(int,row[7:])
            assert 0<=u<l<=v<n and v>h
            assert (r,b) in blocked
            blocked.remove((r,b))
        assert not blocked
    if options:
        size,b = min(options)
        assert f'smallest tested precision that fits is {min(p for _,p in options)} bits' in text
        assert f'occupies {size:,} bytes at {b} bits' in text
    else:
        assert 'none of the tested grids fit' in text


if __name__=='__main__':
    check(Path(__file__).with_name('Results.md').read_text())
    print('PASS record counts, impossible-cell witnesses, costs and sufficient precision')
