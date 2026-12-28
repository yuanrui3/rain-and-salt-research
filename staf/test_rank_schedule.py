"""Reconcile the context, unknown-gain and repair counts in the article."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    return [line.split() for line in (HERE/f'rank-{name}.txt').read_text().splitlines()]


def main():
    graph = rows('graph')
    assert graph[0][5]=='7' and graph[1][3]=='1396'
    family = rows('family')
    assert family[0][1::2]==['58','3','55','1']
    unknown = rows('unknown')
    assert unknown[1][2]==graph[1][3] and unknown[1][4]=='1562'
    assert unknown[3][2:5]==['0','unknown','10']
    assert unknown[7][4]=='0' and unknown[8][1::2]==['58','42','0','0']
    extra = rows('extra')
    assert sum(int(k.split(':')[1]) for k in extra[1][1:])==58
    assert len(extra[2:-1])==3 and extra[-1][1]=='4'
    assert rows('schedule')==[['schedule','0'],['time','302'],['color','0']]
    paper = (HERE.parent/'PAPER.md').read_text()
    assert 'ten pairs](staf/RankUnknown.md)' in paper
    assert f'{7*8+2} and {8*8+1} bits respectively' in paper
    print('PASS minimum raw readings and schedule costs')


if __name__=='__main__':
    main()
