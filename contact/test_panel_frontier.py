"""Verify the two positive designs against all walks via their minimal intervals."""
from itertools import combinations
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from test_phase_channels import reconstruct,membership
from test_free_components import verify as verify_exclusion


def verify_examples():
    with redirect_stdout(StringIO()):
        fields = reconstruct()
    for sites,extra in [((0,1,2,3,4,5,13,15),{0:0,4:1}),((0,1,2,3,4,5,9,13,15),{})]:
        assert len(sites)+len(extra)==18-len(sites)
        data = {}
        for seed,table in fields.items():
            for d in range(-16,17):
                readings = []
                for z in range(-2,3):
                    q = table[19+d+z]-table[18+d+z]
                    readings.append([tuple(q[i,[3,extra[i]]]) if i in extra else (q[i,3],) for i in sites])
                data[seed,d] = readings
        assert len(data)==132
        for a,b in combinations(data.values(),2):
            strong = [sum(x!=y for x,y in zip(row,col,strict=True))>=2
                      for row,col in zip(a,b,strict=True)]
            assert all(any(strong[j:j+3]) for j in range(3))


def check():
    verify_examples()
    with redirect_stdout(StringIO()):
        verify_exclusion()
        _,shift,joint = membership(reconstruct(),[0,1,2,3])
    root = Path(__file__).resolve().parent
    text = (root/'PanelFrontier.md').read_text()
    for group in (shift,joint):
        assert min(mask.bit_count() for mask in group)==8
        # Relax everything else. No smaller element may survive these exclusions.
        possible = {(s,c) for s in range(8,17) for c in range(s,4*s+1) if s>8 or c>=10}
        frontier = {(s,c) for s,c in possible
                    if not any(i<=s and j<=c and (i,j)!=(s,c) for i,j in possible)}
        assert frontier=={(8,10),(9,9)}
        for site_price,scalar_price,want in [(2,1,{8}),(1,2,{9}),(1,1,{8,9})]:
            cost = {(s,c):s*site_price+c*scalar_price for s,c in possible}
            assert {s for (s,c),v in cost.items() if v==min(cost.values())}==want
    assert '| 8 | 10 | Roughness at 0, 1, 2, 3, 4, 5, 13, 15 plus normal x at 0 and y at 4 |' in text
    assert '| 9 | 9 | Roughness at 0, 1, 2, 3, 4, 5, 9, 13, 15 |' in text
    paper = (root.parent/'PAPER.md').read_text()
    assert paper.count('(contact/PanelFrontier.md)')==1
    assert 'Eight sites required ten scalar differences per visit. Nine sites needed just nine roughness differences.' in paper
    assert 'signed differences of rounded components at registered sites before any loss' in paper
    print('PASS both tasks, 132 candidates, (8,10) and (9,9)')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
