"""Rebuild the examples and count table from the archived second moments."""
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def validate(report, paper):
    lines = (HERE/'scores.txt').read_text().splitlines()
    rows = [list(map(D, row.split()[1:4])) for row in lines[1:34]]
    a,b,c = rows[7]
    parts = [a,c,b,(a+2*b+c)/4]
    for v in parts:
        text = f'{v*10**9:+.2f}'.replace('-', '−')
        assert text.lstrip('+') in report
    values = [(x,(x+2*y+z)/4,z) for x,y,z in rows]
    assert values[0][0]<0<min(values[0][1:])
    table = [row.split('|')[2:5] for row in report.splitlines() if row.startswith('| ')][1:]
    for col, row in zip(zip(*values[1:], strict=True),table,strict=True):
        assert [sum(v<0 for v in col),sum(v==0 for v in col),sum(v>0 for v in col)] == list(map(int,row))
    both = {j for j,(x,_,z) in enumerate(values) if j and max(x,z)<0}
    loss = {j for j in both if rows[j][1] > 0 and rows[j][1]**2 > rows[j][0]*rows[j][2]}
    assert len(both)==7 and loss=={3,7,22,26}
    assert 'four of those seven' in report and 'four of those seven' in paper
    assert '1/3 on rime suffice for assignments 3 and 26, and 1/2 for 7 and 22' in report
    assert '0.11232474' in report and '0.11232475' in report
    assert 'Assignment 15 reached equality first' in report


def run():
    report = (HERE/'Results.md').read_text(encoding='utf8')
    src = HERE.parent/'PAPER.md'
    if not src.is_file():
        src = HERE.parent/'Manuscript.md'
    paper, = [s for s in src.read_text(encoding='utf8').splitlines() if '(state-metric/Results.md)' in s]
    validate(report,paper)
    for token in ('four of those seven','34.75','0.11232474','Assignment 15',' 27 '):
        try:
            validate(report.replace(token,'0'),paper)
        except AssertionError:
            continue
        raise AssertionError(token)
    print('PASS assignment 7, three measurements, four witnesses and five rejected edits')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
