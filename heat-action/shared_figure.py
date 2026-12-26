"""Draw the three single-equality sections from exact analytic bounds."""
from fractions import Fraction as Q
from html import escape
from shared_errors import generators,section

INK = '#163748'
SOFT = '#476270'
TEAL = '#096859'
GOLD = '#aa4715'
CASES = [('0012','Same weather order','a = b'),('0102','Same action','a = c'),
         ('0112','Opposite order and action','b = c')]


def draw():
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="552" viewBox="0 0 1200 552" role="img" aria-labelledby="title desc">',
            '<title id="title">Which two inputs agree?</title>',
            '<desc id="desc">When interaction loss is four times endpoint loss, the possible action loss divided by endpoint loss is 2, 1 to 3, or 1 to 2.5, depending on which errors coincide.</desc>',
            '<rect width="1200" height="552" fill="#f8faf9"/>',
            '<g font-family="Arial, sans-serif">']
    def label(x,y,t,size=17,color=SOFT,weight=400,align='start'):
        rows.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(t)}</text>')
    def line(a,b,c,d,color,width=1,extra=''):
        rows.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="{color}" stroke-width="{width}"{extra}/>')
    label(34,44,'Which two inputs agree?',30,INK,700)
    label(34,74,'Each panel fixes one equality among four endpoint errors. Axes show loss relative to endpoint loss E > 0.',19)
    for x,c,t in [(35,'#d9e1e6','Unrestricted'),(232,TEAL,'With one equality'),(480,GOLD,'At interaction loss I = 4E')]:
        line(x,105,x+29,105,c,6)
        label(x+39,111,t,17,INK)
    for j,(key,name,relation) in enumerate(CASES):
        left = 62+j*390
        X = lambda x:left+19*x
        Y = lambda y:421-48*y
        label(left,157,name,21,INK,700)
        label(left,186,f'{key}    /    {relation}',17,TEAL,700)
        label(left,213,'Action loss  A / E',15)
        rows.append(f'<polygon points="{left},421 {left},229 {left+304},229" fill="#e3e9ed"/>')
        for k in (0,1,2,3,4):
            line(left,Y(k),X(16),Y(k),'#c4d3d8')
            label(left-12,Y(k)+5,str(k),15,SOFT,400,'end')
        for k in (0,4,8,12,16):
            label(X(k),445,str(k),15,SOFT,400,'middle')
        end = max(x for _,x,y in generators(key))
        a,b = section(key,1,0)
        c,d = section(key,1,end)
        points = [(0,a[0]),(end,c[0]),(end,d[0]),(0,b[0])]
        coords = ' '.join(f'{X(x)},{Y(y)}' for x,y in points)
        rows.append(f'<polygon id="area-{key}" points="{coords}" fill="#9bd3c4" fill-opacity=".8" stroke="{TEAL}" stroke-width="3" stroke-linejoin="round"/>')
        line(X(4),229,X(4),421,GOLD,1.7,' stroke-dasharray="4 5"')
        lo,hi = [s[0] for s in section(key,1,4)]
        line(X(4),Y(lo),X(4),Y(hi),GOLD,5,f' id="slice-{key}"')
        for y in sorted({lo,hi}):
            rows.append(f'<circle cx="{X(4)}" cy="{Y(y)}" r="6" fill="{GOLD}" stroke="white" stroke-width="1.5"/>')
        label(left,475,'Interaction loss  I / E',16)
        val = f'{float(lo):g}' if lo==hi else f'{float(lo):g} to {float(hi):g}'
        label(left,517,'A / E = '+val,21,GOLD,700)
    rows.extend(['</g>','</svg>'])
    return '\n'.join(rows)+'\n'


if __name__=='__main__':
    print(draw(),end='')
