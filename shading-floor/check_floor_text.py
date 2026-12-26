"""Connect the common-heat manuscript comparison to both verified reports."""
from math import asin,degrees
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    return [[x.strip() for x in line[1:-1].split('|')] for line in path.read_text().splitlines()
            if line.startswith('| ')]


if __name__=='__main__':
    paper = (ROOT/'PAPER.md').read_text()
    section = paper.split('**What the grid forces the renderer to get wrong.**',1)[1].split('####',1)[0]
    now = rows(ROOT/'shading-floor/Results.md')
    old = rows(ROOT/'finite-save/Results.md')
    assert any(r[:5]==['Both 32','217732','0','27217','3'] for r in old)
    assert 'from three to two' in section and '30,723-record' in section
    grid = rows(ROOT/'grid-cover/Results.md')
    assert any(r[:5]==['2','32','0','10','30,723'] for r in grid)
    for t in ('-2','-3','-4','All'):
        peaks = []
        for name in ('Normal chord','Roughness'):
            line, = [r for r in now if len(r)==7 and r[:2]==[name,t] and r[-1]=='Agreement']
            assert line[3]==line[4]
            peaks.append(line[4])
            if t=='All':
                assert line[4] in section
                if name=='Normal chord':
                    assert f'{degrees(2*asin(float(line[4])/2)):.3f}°' in section
            if t=='-4':
                assert [name,t,'Reachable','278','7150','(240,63)','(240,62)','(240,62)','147'] in now
        assert ['Both 32',t,*peaks] in old
    print('PASS common-heat manuscript, degrees, witnesses and prior rounding comparison')
