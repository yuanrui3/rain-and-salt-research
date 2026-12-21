"""Compact sign chart from certified continuous roots."""
from fractions import Fraction as F
from width_table import MATERIALS,GROUPS,ORIGINS,HERE,parse,baseline


def segments(roots,pattern):
    cuts = [F(0)]+[(a+b)/2 for a,b,_ in roots if 0<(a+b)/2<1]+[F(1)]
    return list(zip(cuts[:-1],cuts[1:],pattern,strict=True))


def draw(rows):
    ink = '#18323b'
    colors = {'-':'#007265','+':'#c15a2d','0':'#aebbbd'}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="828" viewBox="0 0 1150 828">',
           '<title>Which texture gives less lighting error as footprint width changes?</title>',
           '<desc>Each panel has sixteen rows for the different placements. Teal favours Area and orange favours Original. Dashed lines mark the 4 and 6 mm limits.</desc>',
           '<rect width="1150" height="828" fill="#fcfbf6"/>',
           f'<g font-family="DejaVu Sans,sans-serif" fill="{ink}">']
    def text(x,y,s,size=15,anchor='start',bold=False,color=ink):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{700 if bold else 400}" fill="{color}">{s}</text>')
    text(30,37,'Which texture gives less lighting error as the footprint changes?',24,bold=True)
    text(30,72,'Area wins',17,bold=True,color=colors['-'])
    text(163,72,'Original wins',17,bold=True,color=colors['+'])
    text(327,72,'Grey indicates a tie. Dashed lines mark 4 and 6 mm. The encoder targets 5 mm.',16)
    for c,m in enumerate(MATERIALS):
        x = 82+370*c
        text(x+143,112,m.capitalize(),21,'middle',True)
        for j,g in enumerate(GROUPS):
            y = 156+317*j
            text(x,y-15,('In-plane lights','Off-plane lights')[j],16,bold=True)
            for k,o in enumerate(ORIGINS):
                top = y+15*k
                *_,roots,pattern = rows[m,o,g]
                text(x-11,top+11,f'{o[0]}, {o[1]}',12,'end',k==0)
                key = f'{m}-{g}-{o[0]}{o[1]}'
                svg.append(f'<g id="{key}">')
                for a,b,s in segments(roots,pattern):
                    svg.append(f'<rect x="{x+float(a)*290:.7f}" y="{top}" width="{float(b-a)*290:.7f}" height="12" fill="{colors[s]}"/>')
                for a,b,_ in roots:
                    p = x+float(a+b)*145
                    svg.append(f'<path d="M{p:.7f} {top} v12" stroke="#fcfbf6" stroke-width="1.2"/>')
                svg.append('</g>')
            for mark in (0,2,4,5,6,8,10):
                p = x+29*mark
                text(p,y+256,mark,13,'middle',mark==5)
                if mark in (4,6):
                    svg.append(f'<path d="M{p} {y-4} v246" stroke="#122936" stroke-dasharray="4 3" stroke-width="1.6"/>')
    text(30,778,'Horizontal axis shows square width in millimetres. Each row is one texture offset (x, y).',16)
    text(30,807,'White ticks locate ties. Narrow intervals and nearby roots can overlap at this scale.',15)
    return '\n'.join(svg+['</g>','</svg>'])+'\n'


if __name__=='__main__':
    prior = baseline((HERE/'refine.txt').read_text().splitlines())[1]
    print(draw(parse((HERE/'width.txt').read_text().splitlines(),prior)),end='')
