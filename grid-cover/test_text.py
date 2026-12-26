"""Pair the finite table controls with the minimum counts without re-fitting."""
from pathlib import Path


def rows(text,size):
    table = [[c.strip().replace(',','') for c in line.strip('|').split('|')]
             for line in text.splitlines() if line.startswith('| ')]
    return [row for row in table if len(row)==size]


def check(guide,paper,grid,rounded):
    reference = {row[0]:row for row in rows(rounded,7)}
    summary = [row for row in rows(grid,7) if row[0]=='2']
    assert [row[1] for row in summary]==['16','24','32','48']
    assert [row[-1] for row in summary]==['Impossible cell']*2+['Fits']*2
    assert all(row[2]=='0' for row in summary)
    assert [row[3] for row in summary[2:]]==['10','0']
    controls = {row[0]:row for row in rows(guide,4)}
    for row in summary[2:]:
        bits = row[1]
        old = reference['Both '+bits]
        new = controls['Designed on grid '+bits+' bits']
        assert controls['Rounded '+bits+' bits'][1:]==['27217',old[1],old[4]]
        assert new[1:]==[row[4],row[5],'2']
    cost = int(summary[2][5])
    old_cost = int(reference['Both 48'][1])
    saved = old_cost-cost
    assert f'{saved:,} fewer bytes' in guide and f'about {100*saved/old_cost:.0f}%' in guide
    assert 'Ten paths contain no grid point at 32 bits' in guide
    edge, = [row for row in rows(grid,4) if row[0]=='2']
    assert int(edge[2])==int(summary[2][4])==int(summary[3][4])
    assert int(edge[3])==int(edge[2])-int(edge[1])
    body = paper.split('**Choosing representable values from the start.**')[1].split('#### How lighting')[0]
    for value in (cost,old_cost,int(edge[2]),int(edge[3])):
        assert f'{value:,}' in body
    blocked, = [r for r in rows(grid,9) if r[:2]==['2','24']]
    k,m = int(blocked[2]),2**24-1
    assert f'{k-1:,}/{m:,} through {k:,}/{m:,}' in guide
    assert '1,670, 4,140 and 6,410 seconds' in guide


def test(guide,paper,grid,rounded):
    check(guide,paper,grid,rounded)
    for text,old in ((guide,'80,818'),(guide,'368,670'),(guide,'6,410 seconds'),
                     (guide,'36,503/'),(paper,'3,506'),(paper,'245,780')):
        assert old in text
        try:
            check(guide.replace(old,'0'),paper.replace(old,'0'),grid,rounded)
        except AssertionError:
            continue
        raise AssertionError('Altered comparison accepted')
    print('PASS paired finite table controls and six altered claims')


if __name__=='__main__':
    here = Path(__file__).resolve().parent
    test((here/'README.md').read_text(),(here.parent/'PAPER.md').read_text(),
         (here/'Results.md').read_text(),(here.parent/'finite-save'/'Results.md').read_text())
