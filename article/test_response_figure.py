from decimal import Decimal as D
from pathlib import Path
from xml.etree.ElementTree import fromstring
from response_figure import draw,values

ROOT = Path(__file__).resolve().parents[1]


def check(root,svg):
    source = (root/'penalties/weather.txt').read_text()
    summary = (root/'penalties/README.md').read_text().splitlines()
    assert draw(values(source))+'\n'==svg
    chart = fromstring(svg)
    circles = chart.findall('.//{*}circle')
    squares = chart.findall(".//{*}rect[@width='12']")
    labels = [x.text for x in chart.findall('.//{*}text') if x.get('x') in ('888','990')]
    assert len(circles)==len(squares)==6 and len(labels)==14
    for i,(dot,square) in enumerate(zip(circles,squares)):
        key = ['Thickness','Roughness','Normal'][i//2]
        metric = 'drift' if i%2==0 else 'error'
        entry, = [x for x in summary if x.startswith(f'| {key} response {metric}')]
        low,high,_,coarse = map(D,entry.strip('|').split('|')[1:])
        radius = D('0.000000005')
        for j,(observed,coord) in enumerate(((high,D(dot.get('cx'))),(coarse,D(square.get('x'))+6))):
            minimum = (observed-radius)/(low+radius)
            maximum = (observed+radius)/(low-radius)
            ratio = (coord-312)/400
            assert minimum-D('0.000002')<=ratio<=maximum+D('0.000002')
            printed = D(labels[2+2*i+j])
            assert abs(printed-100*ratio)<D('0.0052')
        assert low>coarse and high>coarse
    print('PASS twelve plotted ratios against independent rounded tables and coordinates')


if __name__=='__main__':
    check(ROOT,(ROOT/'article/response.svg').read_text())
