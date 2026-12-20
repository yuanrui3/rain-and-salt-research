"""Plot the exact two-dimensional projection and the two squared-error rankings."""
from footprint_lp import constraints,endpoints
from fractions import Fraction as Q

DARK = '#153341'
TEAL = '#086b65'
AMBER = '#a45217'
GRAY = '#516b76'


def draw():
    p = (Q(1,2),Q(1,2),0)
    q = (0,Q(1,2),Q(1,2))
    rows = constraints(3,160,[(0,1,40),(1,2,40)],[(p,10,10)])
    (lo,hi),proof = endpoints(rows,q)
    assert (lo,hi)==(0,40) and proof[1][0]==(0,20,60)
    tie = (35+55)//2
    outer = 10+(40+40)//2
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="534" viewBox="0 0 960 534" role="img" aria-labelledby="title desc">',
           '<title id="title">Shared film constraints change the prediction comparison</title>',
           '<desc id="desc">The joint set gives zero to forty micrometres. A looser bound includes targets on both sides of the tie at forty-five.</desc>',
           '<rect width="960" height="534" fill="white"/>']
    def label(x,y,s,size=16,color=DARK,bold=False,align='start'):
        svg.append(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{align}">{s}</text>')

    def line(x,y,u,v,col,width=1,dashed=False):
        extra = ' stroke-dasharray="6 5"' if dashed else ''
        svg.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{col}" '
                   f'stroke-width="{width}"{extra}/>')

    def dot(x,y,color):
        svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')

    label(35,40,'Can the target average reach the tie at 45 µm?',26,bold=True)
    label(35,68,'A sensor averages A and B. The two predictions concern B and C.',17,GRAY)
    label(35,116,'Which films can coexist?',19,bold=True)
    label(35,143,'Height at C (µm)',15,GRAY)
    X = lambda b: 75+13*b
    Y = lambda c: 452-3.5*c
    for c in range(0,81,10):
        label(60,Y(c)+5,c,14,GRAY,align='end')
        line(X(0),Y(c),X(25),Y(c),'#dbe4e7')
    for b in range(0,26,5):
        label(X(b),477,b,14,GRAY,align='middle')
    label(216,505,'Height at B (µm)',15,GRAY,align='middle')
    points = ' '.join(f'{X(b)},{Y(c)}' for b,c in [(0,0),(20,0),(20,60),(0,40)])
    svg.append(f'<polygon points="{points}" fill="#c7e7e1" stroke="{TEAL}" stroke-width="2"/>')
    line(X(0),Y(0),X(25),Y(0),DARK)
    line(X(0),Y(0),X(0),Y(80),DARK)
    line(X(10),Y(80),X(25),Y(65),AMBER,2,True)
    label(350,188,'Tie at 45',15,AMBER,True,'middle')
    dot(X(20),Y(60),TEAL)
    label(293,232,'Maximum T = 40',15,TEAL,True,'end')
    line(299,230,330,240,TEAL)
    label(202,354,'Feasible pairs',16,TEAL,True,'middle')
    label(470,116,'Which prediction is closer?',19,bold=True)
    label(470,143,'Target T = mean height at B and C (µm)',15,GRAY)
    t = lambda x: 486+7*x
    for x in range(0,61,10):
        line(t(x),191,t(x),389,'#dbe4e7')
        label(t(x),416,x,14,GRAY,align='middle')
    line(t(tie),190,t(tie),391,AMBER,2,True)
    label(t(tie),179,'Tie at 45',15,AMBER,True,'middle')
    for y,cap,title in [(248,outer,'Separate bounds'),(327,hi,'Joint constraints')]:
        label(486,y-23,title,16,bold=True)
        line(t(0),y,t(cap),y,TEAL,12)
        if cap>tie:
            line(t(tie),y,t(cap),y,AMBER,12)
        label(t(cap)+11,y+5,cap,14,bold=True)
    line(t(0),389,t(60),389,DARK)
    for x,col in [(35,TEAL),(55,AMBER)]:
        dot(t(x),389,col)
        label(t(x),378,x,14,col,True,'middle')
    for i,(x,col) in enumerate([(35,TEAL),(55,AMBER)]):
        dot(487,460+27*i,col)
        label(503,465+27*i,f'{x} µm gives smaller squared error',15,col)
    return '\n'.join(svg+['</svg>'])


if __name__=='__main__':
    print(draw())
