"""Plot expected advantages relative to the independent case, one scale per row."""
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path

from check_expected import verify


def figure(text,original):
    verify(text,original)
    lines = text.splitlines()
    mu = list(map(Q,lines[1].split()[1:5]))
    witness, = [r.split() for r in lines if r.startswith('neural.any.low ')]
    assert witness[-2:]==['0','0']
    marks = list(map(Q,witness[1:5]))
    labels = ['Roughness · 8 s','Normal · 8 s','Roughness · 12 s','Normal · 12 s']
    ink,gray,teal,orange = '#193444','#49606a','#126c65','#b44b20'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 444">',
           '<title>The network has lower expected error even when it never wins all four comparisons together.</title>',
           '<rect width="960" height="444" fill="#fcfbf7"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,s,size=15,color=ink,anchor='start',weight=400):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
    def bar(x1,x2,y,w,color):
        svg.append(f'<path d="M{x1} {y} H{x2}" stroke="{color}" stroke-width="{w}"/>')
    def point(x,y):
        svg.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{orange}" stroke="white" stroke-width="1.5"/>')
    label(32,40,'Lower expected error, even with no simultaneous wins',26,ink,'start',700)
    label(32,70,'Reduction in squared error relative to the table. Each row sets its independent-shift reduction to 100%.',16,gray)
    bar(34,72,103,15,'#aec9d4')
    label(82,108,'Bound for any pairing')
    bar(275,313,103,6,teal)
    label(323,108,'Exact range with fair signs')
    point(576,103)
    label(590,108,'One pairing with zero four-way wins')
    def x(p):
        assert 0<=p<=130
        return format(211+5.4*float(p),'.2f')
    for tick in (0,25,50,75,100,125):
        stroke = gray if tick in (0,100) else '#dce2e3'
        svg.append(f'<path d="M{x(tick)} 140 V355" stroke="{stroke}" stroke-width="1.3"/>')
        label(x(tick),380,'Tie' if tick==0 else str(tick)+'%',15,gray,'middle')
    for i,row in enumerate(lines[-4:]):
        _,low,high,sign,r2,status = row.split()
        assert sign=='negative' and status=='excluded' and mu[i]<0
        # Round the relative radius outwards to 0.01 percentage point.
        q = Q(r2)*10**8/mu[i]**2
        k = isqrt(q.numerator//q.denominator)
        radius = Q(k+(k*k<q),100)
        assert 0<=radius<24
        def at(v):
            return x(100*Q(v)/mu[i])
        y = 166+i*54
        label(32,y+6,labels[i],17)
        bar(x(100-radius),x(100+radius),y,20,'#aec9d4')
        bar(at(high),at(low),y,6,teal)
        point(at(marks[i]),y)
    label(32,420,'Both shift coordinates are uniform from −2.5 to +2.5 mm. The outer bounds can be wider than the attainable ranges.',15,gray)
    return '\n'.join(svg+['</g></svg>'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    folder = Path(__file__).resolve().parent
    print(figure((folder/'expected.txt').read_text('ascii'),(folder/'results.txt').read_text('ascii')))
