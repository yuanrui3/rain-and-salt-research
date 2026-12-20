"""Check the displayed grid and its labels against the independent decision table."""
from xml.etree import ElementTree as ET
from check_offsets import ROOT,POSITIONS,published,rows


def run():
    grid = published()
    article = (ROOT/'OffsetResults.md').read_text().splitlines()
    assert [s for s in article if s.startswith(('| sites |','| blocks |'))]==list(rows(grid))
    assert not any(x in article for x in ('TABLE','DECISION','DETAILS'))
    figure = ET.parse(ROOT/'offsets.svg').getroot()
    text = list(figure.iter('{http://www.w3.org/2000/svg}text'))
    labels = [(int(x.get('x')),int(x.get('y')),int(x.text))
              for x in text if x.get('font-size')=='26']
    assert len(labels)==32
    for k,name in enumerate(('sites','blocks')):
        panel = sorted((y,x,v) for x,y,v in labels if (x>465)==bool(k))
        assert len(set((x,y) for y,x,_ in panel))==16
        assert [v for _,_,v in panel]==[grid[name,u,v][0][2] for u,v in POSITIONS]
        total = sum(grid[name,u,v][0][3] for u,v in POSITIONS)
        assert any(label.text==f'{total} of 16 positions met the full rule'
                   and (int(label.get('x'))>465)==bool(k) for label in text)
    print('PASS all 32 figure cells, totals and the offset-averaged summary')


if __name__=='__main__':
    run()
