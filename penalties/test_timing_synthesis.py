"""Verify schedule and exposure claims against independent checked tables."""
from pathlib import Path
from fractions import Fraction as F


def verify(paper,alloc,overlap,margins):
    lead = '**A pooled timing table can hide a reversal.**'
    assert paper.count(lead)==1
    first,second = paper.split(lead)[1].strip().split('\n\n')[:2]
    lines = [line.split() for line in alloc.splitlines()]
    assert [r[:3] for r in lines[:6]]==[[g,k,h] for g in ['0','64'] for k,h in
                                       [('both','main'),('both','coarse'),('main','coarse')]]
    mid,lo,hi,cut = map(F,lines[0][3:7])
    assert lo<mid<0<hi and F('.000225')<cut<F('.000226')
    assert abs(cut-abs(mid)/(hi-lo))<F(1,10**13)
    assert all(F(r[4])>0 and r[6]=='none' for r in lines[1:6])
    assert lines[-1]==['overlap','82']
    assert 'maximum least 6' in overlap.splitlines() and 'maximum most 82' in overlap.splitlines()
    entries = [line.split('|') for line in margins.splitlines()
               if line.startswith('| Independent |') and '10⁻' in line]
    assert len(entries)==12 and sum(r[3].strip()=='10⁻⁶' for r in entries)==4
    for item in ('0.000226','gain 64','lower penalty won','coarse solver beat both',
                 '82 storms','six IDs','ClipOverlap.md','ClipAllocation.md'):
        assert item in first
    for item in ('eleven times','four of the twelve','one millionth','1/16 to 64',
                 'ClipMargin.md','ClipRegion.md'):
        assert item in second


if __name__=='__main__':
    base = Path(__file__).parent
    verify(*[(base/n).read_text() for n in ('../PAPER.md','clip-allocation-checked.txt',
                                             'clip-overlap.txt','ClipMargin.md')])
