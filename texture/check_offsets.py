"""Independently reconstruct all offset decisions from the printed phase differences."""
from pathlib import Path
from math import fsum,isfinite
from itertools import product

ROOT = Path(__file__).parent
POSITIONS = [(str(x),str(y)) for y in range(4) for x in range(4)]
TILES = [str(i) for i in range(72814,72822)]
EPS = 1e-12


def check_near(a,b):
    if len(a)!=len(b) or not all(abs(x-y)<=EPS for x,y in zip(a,b)):
        raise ValueError('offset arithmetic mismatch')


def average(rows):
    return tuple(fsum(col)/len(rows) for col in zip(*rows,strict=True))


def decide(rows):
    e,i,_ = average(rows)
    highs = [j for j,x in enumerate(rows) if x[0]>EPS]
    lows = [j for j,x in enumerate(rows) if x[1]<-EPS]
    count = len(set(highs).intersection(lows))
    return (len(highs),len(lows),count,int(count>=7 and e>EPS and i<-EPS))


def parse(text,baseline):
    lines = iter(text.splitlines())
    assert next(lines)=='fixed column row tile delta_E delta_I delta_C'
    table = {}
    for kind in ('sites','blocks'):
        grids = []
        decisions = []
        for u,v in POSITIONS+[('all','all')]:
            tile_rows = []
            for tag in TILES+['mean']:
                row = next(lines).split()
                assert len(row)==7 and row[:4]==[kind,u,v,tag]
                vals = tuple(map(float,row[4:]))
                assert all(map(isfinite,vals))
                e,i,c = vals
                check_near([4*e+c],[i])
                if tag=='mean':
                    check_near(vals,average(tile_rows))
                else:
                    if u==v=='0':
                        check_near(vals,baseline[tag])
                    if u=='all':
                        check_near(vals,average([g[len(tile_rows)] for g in grids]))
                    tile_rows.append(vals)
            stats = decide(tile_rows)
            expected = ['decision',kind,u,v,*map(str,stats)]
            assert next(lines).split()==expected
            table[kind,u,v] = (stats,average(tile_rows))
            if u!='all':
                grids.append(tile_rows)
                decisions.append(stats)
        a,b,c,d = zip(*decisions)
        summary = [min(a),min(b),min(c),max(a),max(b),max(c),sum(d)]
        assert next(lines).split()==['range',kind,*map(str,summary)]
        row = next(lines).split()
        assert row[:2]==['repairs',kind] and len(row)==4
        assert all(0<=int(x)<=16*8*3*512*4*64 for x in row[2:])
    assert not list(lines)
    return table


def published():
    old = [s.split() for s in (ROOT/'replay.txt').read_text().splitlines()]
    base = {s[2]:tuple(map(float,s[4:])) for s in old
            if s[:2]==['2','normal'] and s[2] in TILES and s[3]=='difference'}
    assert len(base)==8 and decide(list(base.values()))==(7,6,5,0)
    return parse((ROOT/'offsets.txt').read_text(),base)


def rows(table):
    for kind in ('sites','blocks'):
        cells = [table[kind,x,y] for x,y in POSITIONS]
        counts = [c[0][2] for c in cells]
        passed = sum(c[0][3] for c in cells)
        stats,mean = table[kind,'all','all']
        yield (f'| {kind} | {min(counts)}–{max(counts)} | {passed}/16 | '
               f'{mean[0]:+.5e} | {mean[1]:+.5e} | {mean[2]:+.5e} | '
               f'{stats[2]}/8 | {"yes" if stats[3] else "no"} |')


if __name__=='__main__':
    for line in rows(published()):
        print(line)
