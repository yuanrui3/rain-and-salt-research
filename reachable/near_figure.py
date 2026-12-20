"""Continuous readings and the corresponding stored frost codes."""
from fractions import Fraction as F
from nearby import LEFT,RIGHT,analytic,between


def draw():
    a,b = between(32)
    assert b-a<F(1,10**10)
    root = (a+b)/2
    ink,gray,one,two = '#173744','#4b6369','#9f421a','#007268'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 538">',
           '<title>Only the short-first schedule crosses the half-code boundary.</title>',
           '<rect width="1000" height="538" fill="#fcfbf7"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def text(x,y,label,size=16,color=ink,align='start',weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{align}" font-weight="{weight}">{label}</text>')
    def line(x,y,u,v,color='#d5dcdd',width=1,dash='none'):
        svg.append(f'<path d="M{x} {y} L{u} {v}" fill="none" stroke="{color}" '
                   f'stroke-width="{width}" stroke-dasharray="{dash}"/>')
    text(32,43,'Reversing two ice updates changes which readings round down',26,ink,'start',700)
    text(32,75,'Same cold forcing for 32 minutes. Each point on the horizontal axis represents one starting state.',17,gray)
    def px(h):
        return format(float(105+840*(h-LEFT)/(RIGHT-LEFT)),'.3f')
    def py(value):
        return format(float(312-800*(value-F(45,100))),'.3f')
    for tick in range(45,66,5):
        y = float(py(F(tick,100)))
        line(105,y,945,y,gray if tick==50 else '#d5dcdd',1.3,'5 4' if tick==50 else 'none')
        text(89,y+5,format(tick/100,'.2f'),15,gray,'end')
    text(32,123,'Continuous frost × 255',17,ink,'start',700)
    for i,(name,color) in enumerate([('8 then 24 min',one),('24 then 8 min',two)]):
        x = 562+200*i
        line(x,117,x+35,117,color,4)
        text(x+46,123,name,16,color)
        points = []
        for j in range(101):
            h = LEFT+(RIGHT-LEFT)*j/100
            f = analytic(h)[i][2]
            points.append(f'{px(h)},{py(f*255)}')
        svg.append(f'<polyline points="{" ".join(points)}" stroke="{color}" fill="none" stroke-width="3.5"/>')
    mark = px(root)
    line(mark,151,mark,450,gray,1.3,'4 5')
    svg.append(f'<circle cx="{mark}" cy="272" r="5.5" fill="{one}"/>')
    text(float(mark)+11,254,'≈ 0.163417',15,one)
    text(32,349,'Stored code',17,ink,'start',700)
    for y in (375,427):
        text(89,y+5,'1' if y==375 else '0',16,gray,'end')
    line(105,371,945,371,two,4)
    line(105,379,mark,379,one,4)
    line(mark,379,mark,427,one,2,'3 4')
    line(mark,427,945,427,one,4)
    text(940,409,'Only the 8 + 24 split rounds down',16,one,'end')
    line(105,451,945,451,gray)
    for i in range(6):
        tick = LEFT+F(i,500)
        x = px(tick)
        line(x,451,x,457,gray)
        text(x,478,format(float(tick),'.3f'),15,gray,'middle')
    text(525,513,'Initial heat in mm ice equivalent',17,ink,'middle')
    return '\n'.join(svg+['</g></svg>'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(draw())
