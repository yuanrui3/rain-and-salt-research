"""Verify the manuscript and the retrospective placement note from score rows."""
from pathlib import Path
from decimal import Decimal as D
from statistics import mean

ROOT = Path(__file__).resolve().parent
TILES = list(range(72814,72822))


def check(paper,note):
    lines = [x.split() for x in (ROOT/'scores.txt').read_text().splitlines()]
    section = paper.split('#### Can a smaller material')[1].split('### 3.4')[0]
    def need(phrase):
        assert section.count(phrase)==1,phrase
    size = {r[0]:int(r[1]) for r in lines[1:5]}
    assert size['level']==size['change']
    need(f"extra {size['change']-size['offset']:,} bytes per tile")
    masks = {int(r[0]):list(map(int,r[1:])) for r in lines[6:14]}
    assert sorted(masks)==TILES
    chosen = sum(r[1] for r in masks.values())
    sites = sum(r[4] for r in masks.values())
    assert sites==64*len(TILES)
    need(f'{chosen:,} of {1024*len(TILES):,} blocks, including all {sites} sampled blocks')
    data = {}
    for row in lines:
        if row[0]=='2':
            _,u,v,p,m = row[:5]
            key = (int(p),4*int(v)+int(u),m)
            assert key not in data
            data[key] = D(row[6])*10**6
    assert len(data)==16*8*4
    gap = [mean(data[p,j,'change']-data[p,j,'level'] for p in TILES) for j in range(16)]
    assert sum(x>0 for x in gap)==13 and sum(x<0 for x in gap)==3
    need('Thirteen of sixteen positions favoured Level')
    for k,lower in [(8,'−0.020846'),(9,'+0.005257')]:
        assert format(mean(sorted(gap)[:k]),'+.6f').replace('-','−')==lower and lower in note
    for n,title in [(1,'Original corner'),(16,'All sixteen')]:
        result = []
        for p in TILES:
            frac = D(masks[p][3])/64
            d,b,l,c = [mean(data[p,i,k] for i in range(n))
                       for k in ('anchored','offset','level','change')]
            assert b==c
            random = d+(b-d)*frac
            if n==16:
                assert l<b and l<d and b<random
            result.append((l,c,c-random,random-l,c-l,(b-l)/(1-frac),(l-d)/frac))
        l,c,mix,place,diff,gd,gb = map(mean,zip(*result))
        row = '| '+title+' | '+' | '.join(f'{x:+.6f}'.replace('-','−') for x in (mix,place,diff))+' |'
        assert row in note
        for value in (gd,gb):
            assert format(value,'+.3f').replace('-','−') in note
        need(f'from {l:.3f} to {c:.3f} millionths')
        if n==1:
            assert sum(row[4]<D('-1e-6') for row in result)==5
            need('five of eight tiles, below the seven required')
            need(f'saved {place:.3f} millionths at the original corner')
        else:
            need(f'and {place:.3f} millionths across the sampled blocks')
            need('Change increased error on every tile')


if __name__=='__main__':
    path = ROOT.parent/'PAPER.md'
    paper = (path if path.exists() else ROOT.parent/'Manuscript.md').read_text()
    note = (ROOT/'Placement.md').read_text()
    check(paper,note)
    for token in ['8,188','512 sampled','200 bytes','3.036','5.702','0.061',
                  'Thirteen of sixteen','+0.423844','+0.353','+0.005257']:
        try:
            check(paper.replace(token,'?'),note.replace(token,'?'))
        except AssertionError:
            continue
        raise AssertionError('accepted a modified claim '+token)
    print('PASS selector manuscript, placement table and ten rejected edits')
