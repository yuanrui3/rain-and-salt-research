"""Compare a maximum over upward axes with the separate downward witness."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET
from integer_report import parse

ROOT = Path(__file__).resolve().parent
NAVY, TEAL, RUST = '#132f41','#006961','#a13920'


def draw(data,witness):
    records = parse(data)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="554" viewBox="0 0 1050 554" role="img" aria-labelledby="title desc">',
           '<title id="title">Averaging the stamp changes which compression method wins</title>',
           '<desc id="desc">On upward hemisphere axes the maximum gap lies below zero at 5 mm and above zero at the centre. A separate downward hemisphere reversed the 5 mm result.</desc>',
           '<rect width="1050" height="554" fill="#fcfbf7"/>']
    def text(x,y,s,size=16,colour=NAVY,weight=400,align='start'):
        out.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" fill="{colour}" font-weight="{weight}" text-anchor="{align}">{s}</text>')
    def line(x,y,u,v,colour='#cbd7d6',width=1):
        out.append(f'<path d="M{x} {y}L{u} {v}" stroke="{colour}" stroke-width="{width}"/>')
    def screen(t):
        return round(566+5*t,4)
    text(34,38,'CONTACT MARK   /   PAIRED NORMAL MAPS   /   672 BYTES',14,TEAL,700)
    text(34,79,'A footprint changes which encoding wins',32,NAVY,700)
    text(34,112,'Largest mean squared error difference over all upward hemisphere axes, including the equator.',18)
    text(34,139,'Area minus Original, in billionths. Each bar encloses one maximum.',17)
    text(395,186,'Area has less error',17,TEAL,700,'middle')
    text(762,186,'Original has less error',17,RUST,700,'middle')
    for tick in range(-60,81,20):
        x=screen(tick)
        line(x,202,x,357,NAVY if tick==0 else '#cbd7d6',2 if tick==0 else 1)
        text(x,380,str(tick).replace('-','−'),15,NAVY,400,'middle')
    for width,name,y,colour,expected in [('5','5 mm square',248,TEAL,'win'),('0','Centre sample',322,RUST,'witness')]:
        *_,lo,hi,tag = records[width]
        assert tag==expected and -60 < lo*10**9 < hi*10**9 < 80
        text(34,y+6,name,19,NAVY,700)
        a,b = screen(float(lo*10**9)),screen(float(hi*10**9))
        line(a,y,b,y,colour,9)
        for x in (a,b):
            line(x,y-10,x,y+10,colour,3)
        for x,value in ((a,(lo*10**11)//1),(b,-((-hi*10**11)//1))):
            text(x,y-17,f'{value/100:.2f}'.replace('-','−'),15,colour,700,'middle')
    line(34,402,1016,402)
    text(34,435,'Why the axis restriction matters',20,NAVY,700)
    p, = [s.split() for s in witness.splitlines() if s.startswith('axis 5 -z ')]
    delta = F(p[5])*10**9
    assert p[-1]=='loss' and 0 < delta < 1
    text(34,466,f'The downward hemisphere gave a positive gap of {float(delta):.3f} billionths at 5 mm, favouring Original.',17)
    text(34,495,'The bars include rounding and interpolation allowances. They are not confidence intervals.',16)
    text(34,522,'One analytic stamp at eight seconds. Diffuse responses only. Visibility remains untested.',16)
    out.append('</svg>')
    svg = '\n'.join(out)
    ET.fromstring(svg)
    return svg


if __name__=='__main__':
    print(draw((ROOT/'integer.txt').read_text(),(ROOT/'horizon.txt').read_text()))
