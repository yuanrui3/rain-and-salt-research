"""Check every retained survey, link and endpoint against the table."""
from pathlib import Path
import xml.etree.ElementTree as ET

from figure import render

HERE = Path(__file__).resolve().parent
NS = '{http://www.w3.org/2000/svg}'


def run():
    svg = (HERE/'visits.svg').read_text(encoding='utf8')
    assert svg == render()+'\n'
    doc = ET.fromstring(svg)
    def items(tag,attr,y):
        return [e for e in doc.iter(NS+tag) if e.get(attr)==str(y)]
    passes = [int(e.text) for e in items('text','y',140) if float(e.get('x'))<600]
    assert passes == [1,2,3,4,5,10,15,20,25,30,35,40]
    rows = (HERE/'results.txt').read_text().splitlines()[3:]
    for y, expected, row in zip((176,251,326), (passes,[1,5,10,15,20,25,30,35,40],
                                [10,20,30,40]), rows, strict=True):
        circles = items('circle','cy',y)
        assert len(circles) == 14
        retained = {e.get('cx'): p for e,p in zip(circles[:12],passes,strict=True)
                    if e.get('fill')==e.get('stroke')}
        assert list(retained.values()) == expected
        links = items('line','y1',y)
        assert [(retained[e.get('x1')],retained[e.get('x2')]) for e in links[:-1]] == list(zip(expected,expected[1:]))
        for point,key,tick,bound in zip(circles[-2:],('x1','x2'),items('text','y',y+25),
                                        row.split()[3:5],strict=True):
            assert point.get('cx') == links[-1].get(key) == tick.get('x')
            assert abs(float(point.get('cx'))-647-2.15*float(bound)) <= .000501
            assert float(tick.text)==round(float(bound),2)
    print('PASS survey memberships, 22 links and six RMS endpoints')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
