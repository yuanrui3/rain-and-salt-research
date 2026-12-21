"""The two corrected arms and their uncorrected physical control, row by row."""
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METHODS = ('main','both','coarse')
CHANNELS = ('ice','rough','normal')


def values(text):
    rows = [r.split() for r in text.splitlines()]
    def find(*prefix):
        r, = [row for row in rows if tuple(row[:len(prefix)])==prefix]
        return r
    assert find('pairs')[1]=='164'
    for i,key in enumerate(CHANNELS):
        drift = [F(find('modes',m,key)[-1]) for m in METHODS]
        error = [F(find('errors',m,'average')[6+2*i]) for m in METHODS]
        for k,m in enumerate(METHODS):
            a,b = [F(find('errors',m,s)[6+2*i]) for s in ('early','late')]
            assert abs(a+b-2*error[k])<=F(2,10**11)
        for triple in [drift,error]:
            x,y,z = triple
            assert 0<=z<min(x,y) and y<5*x/4
            yield y/x,z/x


def draw(scores):
    ink = '#132e3a'
    green = '#006c68'
    orange = '#af471d'
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="568" viewBox="0 0 1060 568">',
            '<title>Relative drift and error for 164 weather pairs under eight-bit frost</title>',
            '<rect width="1060" height="568" fill="#fcfbf6"/>',
            f'<g font-family="DejaVu Sans, sans-serif" fill="{ink}">']
    def text(x,y,s,size=15,anchor='start',bold=False,color=ink):
        rows.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{700 if bold else 400}">{s}</text>')
    def line(x,y,u,v,color,width=1):
        rows.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{width}"/>')
    def pos(r):
        return round(312+400*float(r),3)
    text(34,43,'Which prediction improved when the training weight rose?',25,bold=True)
    text(34,76,'Each row sets the lower-weight correction to 100. Smaller values mean less drift or less error on that measure.',16)
    for tick in [0,25,50,75,100,125]:
        x = pos(F(tick,100))
        line(x,130,x,443,ink if tick==100 else '#d4dedc',2 if tick==100 else 1)
        text(x,119,str(tick),14,'middle',tick==100)
    text(888,119,'Higher',15,'middle',True,orange)
    text(990,119,'Coarse',15,'middle',True,green)
    scores = list(scores)
    assert len(scores)==6
    for j,(higher,coarse) in enumerate(scores):
        y = 157+104*(j//2)+45*(j%2)
        if j%2==0:
            text(34,y+6,['Thickness','Roughness','Normals'][j//2],17,bold=True)
            if j:
                line(30,y-30,1028,y-30,'#c6d4d2')
        text(198,y+6,'Drift' if j%2==0 else 'Error',16)
        left,right = pos(coarse),pos(higher)
        line(left,y,right,y,'#94a8ae',3)
        rows.append(f'<circle cx="{right}" cy="{y}" r="7" fill="{orange}"/>')
        rows.append(f'<rect x="{left-6:.3f}" y="{y-6}" width="12" height="12" fill="{green}"/>')
        text(888,y+6,f'{float(100*higher):.2f}',16,'middle',True,orange)
        text(990,y+6,f'{float(100*coarse):.2f}',16,'middle',True,green)
    text(34,477,'Higher (circle) uses nine times the weight on the interaction between weather order and update timing.',16)
    text(34,505,'Coarse (square) uses the same physical steps without a learned correction. Zero drift can coexist with error.',16)
    text(34,539,'164 synthetic storm pairs  ·  Eight-bit frost  ·  Fixed neural material  ·  Reference ice coverage',15,bold=True)
    return '\n'.join(rows+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(values((ROOT/'penalties/weather.txt').read_text())))
