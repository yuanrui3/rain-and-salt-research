"""Check the public tables against the independently verified archive."""
from assign_check import HERE,unpack
from assign_report import build
from assign_figure import draw


def main():
    data = unpack((HERE/'assign.txt').read_text())
    text = (HERE/'AssignmentResults.md').read_text()
    assert text.count(build(data))==1 and text.count('\n|')==76
    assert (HERE/'assign.svg').read_text()==draw(data)+'\n'
    for rows in data.values():
        assert sum(r[1] for r in rows)==65536 and rows[8][1]==12870
    print('PASS all four tables, totals and plotted ranges')


if __name__=='__main__':
    main()
