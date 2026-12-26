"""Cross-check offset feasibility and every displayed count by contrast alone."""
from fractions import Fraction as F
from pathlib import Path


def possible(x,y,i,j):
    # If i-j exceeds x-y by one or more codes, a common shift
    # requires the first history at the floor or the second at the ceiling.
    gap = i-j-(F(x)-F(y))
    if gap >= 1:
        return i == 0 or j == 217
    if gap <= -1:
        return j == 0 or i == 217
    return True


def summarize(rows,reverse=False,special=30):
    def pack(x):
        whole,part = divmod(F(x),1)
        return whole + (part >= F(1,2))
    sets = [set(),set(),set()]
    matched = set()
    energy = {}
    for index,row in enumerate(rows):
        x,y,u,v = (*row[2:],*row[:2]) if reverse else row
        a,b,c,d = map(pack,(x,y,u,v))
        sets[0].add(index)
        if (a,b)!=(c,d):
            sets[1].add(index)
        energy[index] = ((a-b)-(c-d))**2
        if energy[index]:
            sets[2].add(index)
        if possible(x,y,c,d):
            matched.add(index)
    counts = [(len(s & matched),len(s)) for s in sets]
    counts.append((sum(energy[i] for i in matched),sum(energy.values())))
    return counts, ('yes' if special in matched else 'no'), energy[special]


def verify(records,report):
    table = [[cell.strip() for cell in line.strip('|').split('|')]
             for line in report.splitlines() if line.startswith('| ')][1:]
    assert len(table) == 4
    for method in ('main','both'):
        for direction in ('forward','reverse'):
            counts,hit,power = summarize(records[method],direction=='reverse')
            assert table.pop(0) == [method,direction,*[f'{a}/{b}' for a,b in counts],hit,str(power)]
            if (method,direction)==('both','forward'):
                a,b = counts[2]
                verdict = 'unresolved' if b == 0 else 'missed' if a <= b-a else 'met'
                assert f'criterion at the higher weight was {verdict}.' in report


if __name__ == '__main__':
    from compatibility_score import inputs
    verify(inputs(),Path(__file__).with_name('CompatibilityResults.md').read_text())
    print('Contrast inequalities reproduced the report counts and decision.')
    root = Path(__file__).resolve().parent
    paper = (root.parent/'PAPER.md').read_text()
    table = (root/'CompatibilityResults.md').read_text()
    for phrase in ('For 32 of 34 pairs with nonzero byte contrast drift at the higher weight',
                   'a different shift of unrestricted size for each pair',
                   '[pair 30](scope/CompatibilityGuide.md) failed forward and passed in reverse'):
        assert paper.count(phrase) == 1
    for side,feasible in [('forward','no'),('reverse','yes')]:
        assert f'| both | {side} | 162/164 | 46/48 | 32/34 | 32/34 | {feasible} | 1 |' in table
        assert f'| main | {side} | 163/164 | 37/38 | 22/23 | 22/23 | yes | 1 |' in table
