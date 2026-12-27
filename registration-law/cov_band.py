"""Illustrate how a relative density limit constrains joint win probabilities."""
from fractions import Fraction as F

LOW = F(2393,16384)
HIGH = F(11195,65536)


def figure():
    def point(a,y):
        return f'{100+800*float(a):.3f},{480-2000*float(y):.3f}'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 650" role="img">',
           '<title>Bounds on the largest possible change in the neural four-way win probability</title>',
           '<desc>The upper bound stays below ten points at a half. The lower bound exceeds ten points at one.</desc>',
           '<rect width="980" height="650" fill="#fcfbf7"/>',
           '<g font-family="Arial, Helvetica, sans-serif" fill="#193444">']
    def text(x,y,s,size=17,anchor='middle',weight=400):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{s}</text>')
    text(44,44,'How far can dependence move the neural win rate?',29,'start',700)
    text(44,76,'Largest possible absolute change from independence, in percentage points',19,'start')
    for i in range(0,21,5):
        y = 480-20*i
        if i==20:
            continue
        out.append(f'<path d="M100 {y}H900" stroke="#c9d2d5"/>')
        text(84,y+6,i,17,'end')
    for j in range(5):
        x = 100+200*j
        out.append(f'<path d="M{x} 108V480" stroke="#dce3e3"/>')
        text(x,507,f'{j/4:g}')
    out.append(f'<polygon points="{point(0,0)} {point(1,HIGH)} {point(1,LOW)}" fill="#90cfbb"/>')
    for k,c in [(LOW,'#126852'),(HIGH,'#193444')]:
        out.append(f'<polyline points="{point(0,0)} {point(1,k)}" stroke="{c}" stroke-width="3" fill="none"/>')
    out.append('<path d="M100 280H900" stroke="#9b431c" stroke-width="2" stroke-dasharray="7 5"/>')
    text(119,266,'Ten-point threshold',17,'start',700)
    text(884,118,'Upper bound for every allowed pairing',17,'end',700)
    out.append('<path d="M850 207V360H830" fill="none" stroke="#126852" stroke-width="1.5"/>')
    text(819,365,'Lower bound at zero correlation',17,'end',700)
    for k in (LOW,HIGH):
        a = F(1,10)/k
        x = float(100+800*a)
        out.append(f'<circle cx="{x:.3f}" cy="280" r="5" fill="#9b431c"/>')
        out.append(f'<path d="M{x:.3f} 285V316" stroke="#9b431c"/>')
        text(round(x),335,f'{float(a):.3f}',16)
    text(500,546,'Allowed relative density deviation A',19,'middle',700)
    text(44,588,'Each offset stays uniform. The joint density lies between 1 − A and 1 + A times the independent density.',17,'start')
    text(44,617,'The shaded region bounds the maximum. Its width reflects uncertainty about the optimum.',17,'start')
    return '\n'.join(out+['</g>','</svg>'])+'\n'


if __name__=='__main__':
    print(figure(),end='')
