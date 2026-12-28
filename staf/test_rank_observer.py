"""Check article claims against the four observer reports."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    return [line.split() for line in (HERE/f'rank-{name}.txt').read_text().splitlines()]


def main():
    obs = rows('observer')
    assert obs[0][1::2]==['480','960','800']
    for gain,label,edges,a,b,loss,count in obs[2:]:
        assert int(loss)+int(count)==960 and int(loss)<=min(int(a),int(b))
        if gain=='unknown' and label=='flag':
            assert [edges,a,b,loss,count]==['10','5','2','2','958']
    assert obs[-2]==['unknown','schedule','0','0','0','0','960']
    tr = rows('transfer')[1:]
    assert all(row[4]=='480' for row in tr)
    assert [480-int(r[3]) for r in tr if r[1:3]==['other','all']]==[19,21]
    comp = rows('component')
    for r in comp[1:]:
        if r[0]=='patterns':
            assert sum(map(int,r[3:]))==480
        else:
            assert r[5:]==['0','480']
    hybrid = rows('hybrid')
    for r in hybrid:
        if r[0]=='unknown' and r[1]!='0':
            assert r[1]==r[2] and r[3:]==['1','16','1']
        if r[0]=='tie':
            assert r[1:5]==['0','0','222','0']
            assert r[7:]==['61','61','62','61','62','62','62']
    assert [r[1] for r in hybrid if r[0]=='unknown']==['76','0','80','0']
    assert [r[-1] for r in hybrid if r[0]=='uncovered']==['89','15','88','18']
    paper = (HERE.parent/'PAPER.md').read_text()
    for s in ('480 of 960 candidates','guarantee 958 candidates','19 of 480 candidates',
              'reverse direction gave 21','same opposing template'):
        assert s in paper
    print('PASS observation, template coverage and single-template dependence')


if __name__=='__main__':
    main()
