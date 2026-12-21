"""Check the archived claims, including agreement at the wrong answer."""
from visit_table import read, table, HERE, MATERIALS, TIMES, NAMES
from visit_figure import draw


def check(lines,text,paper):
    data = read(lines)
    sizes,flags,views,gaps,halves,status = data
    assert status=='pass'
    assert not halves and set(flags.values())=={(0,0)}
    assert all(v[-1]==0 for v in views.values())
    assert list(table(data))==[s for s in text.splitlines() if s.startswith('|')]
    for m in MATERIALS:
        for mode in NAMES:
            assert gaps[m,mode,2]==(0,0,0)
            for s in TIMES:
                size = 718 if mode=='Clear' else 956
                assert sizes[m,mode,s]==(size,size)
                a = views[m,mode,s,8]
                b = views[m,mode,s,14]
                assert abs(b[1]-b[3])<1e-15
                if mode in ('Commit','Clear'):
                    assert a==views[m,'Commit',s,8]
                    assert min(gaps[m,mode,8])>1e-12
                    assert a[1]<min(views[m,k,s,8][1] for k in ('Preview','Independent'))
                else:
                    assert gaps[m,mode,8]==(0,0,0)
                if mode in ('Commit','Preview'):
                    assert b[3]>1e-12
                else:
                    assert b[:4]==(0,0,0,0)
            assert (gaps[m,mode,14][2]>1e-12)==(mode=='Commit')
            assert gaps[m,'Preview',14]==(0,0,0)
    u,v,g = gaps['analytic','Commit',8]
    assert views['analytic','Commit','Late',8][1]<views['analytic','Commit','Early',8][1]
    r = views['analytic','Preview','Early',14][3]
    assert f'{u:.5g} and {v:.5g}' in text
    for value in (g,r):
        assert f'{value:.5g}' in text and f'{value:.5g}' in paper
    for phrase in ('48 streams','956 bytes','718 bytes','no nonpositive',
                   'failed invented control','zero gap on both branches'):
        assert phrase in text


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    lines = (HERE/'visit.txt').read_text().splitlines()
    text = (HERE/'VisitResults.md').read_text()
    path = HERE.parent/'PAPER.md'
    if not path.exists():
        path = HERE.parent/'Manuscript.md'
    paper, = [s for s in path.read_text().splitlines() if '(hodge/VisitResults.md)' in s]
    check(lines,text,paper)
    assert draw(lines)+'\n'==(HERE/'visit.svg').read_text()
    for token in ('0.0015657','0.0046571','718 bytes','956 bytes','4.3329',
                  '0.00067574','failed invented control'):
        try:
            check(lines,text.replace(token,'?'),paper)
        except AssertionError:
            continue
        raise AssertionError('missing check for '+token)
    print('PASS response table, controls, figure, manuscript and seven rejected edits')
