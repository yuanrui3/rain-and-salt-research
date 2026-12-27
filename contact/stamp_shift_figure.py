"""A pair of registered stamp masks at ten seconds."""
from fractions import Fraction as Q
from math import sqrt


def render():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="554" viewBox="0 0 980 554">',
           '<title>How a tiny grid translation changes the shared part of a stamp</title>',
           '<desc>Two 17 by 13 grids at ten seconds. The jointly wet sites retain 104 of 330 and 176 of 374 units of the summed depth difference.</desc>',
           '<rect width="980" height="554" fill="#f7f6f1"/>']
    ink = '#183449'
    teal = '#006d72'
    ochre = '#b84b24'
    def label(x,y,size,message,weight=400,color=ink,align='start'):
        out.append(f'<text x="{x}" y="{y}" font-family="Helvetica,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{align}">{message}</text>')
    label(32,38,26,'How much of the stamp does the wet mask retain?',700)
    label(32,68,17,'Same film at 10 seconds. The grids shift by less than 0.1 mm relative to one another.')
    e = Q(1,256)
    for cx,dx,dy,name in [(250,-e,-e,'Lower bound'),(730,e,e**3,'Upper bound')]:
        out.append(f'<rect x="{cx-219}" y="86" width="438" height="390" rx="13" fill="white"/>')
        label(cx-194,119,18,name,600)
        total = kept = 0
        for i in range(-8,9):
            for j in range(-6,7):
                x,y = i+dx,j+dy
                include = x>0 and y>=0
                amount = (8 if x>0 else 4)-(2 if y<0 else 0)
                if 4*x*x+9*y*y>144:
                    amount = 0
                total += amount
                kept += amount*include
                color = (teal if include else ochre) if amount else '#c4ccd1'
                r = 8*sqrt(amount/8) if amount else 1.6
                out.append(f'<circle cx="{cx+22*i}" cy="{276-22*j}" r="{r:.5f}" fill="{color}"/>')
        label(cx+193,121,27,f'{100*kept/total:.2f}%',700,teal,'end')
        label(cx,449,18,f'{kept} of {total} depth units retained',500,ink,'middle')
    for x,color,s in [(39,teal,'Wet in both branches'),(329,ochre,'Wet only after stamping'),(658,'#c4ccd1','No depth difference')]:
        out.append(f'<circle cx="{x}" cy="503" r="6" fill="{color}"/>')
        label(x+15,509,16,s)
    label(32,537,15,'Colored dot area measures the stamp’s effect on depth. One depth unit is 1/16 mm at one site.')
    out.append('</svg>')
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    print(render(),end='')
