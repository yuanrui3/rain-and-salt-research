"""Four controls on the same scale, with original placement highlighted."""
from pathlib import Path
from math import ceil,log10
from coherence_table import parse,ORIGINS

HERE = Path(__file__).resolve().parent


def values(rows,o):
    row = rows['analytic',o,'plane'][0]
    return [row[i]*1e6 for i in (0,1,4,5)]


def draw(rows):
    data = {o:values(rows,o) for o in ORIGINS}
    peak = max(abs(v) for r in data.values() for v in r) or 1.
    tick = 10**(ceil(log10(peak))-1)
    cap = ceil(peak/tick)*tick
    def y(v):
        return 293-137*v/cap
    def x(i):
        return 170+222*i
    ink,sea,rust = '#162f39','#00635b','#a23e11'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="560" viewBox="0 0 1000 560">',
           '<title>Which spatial products change the ranking?</title>',
           '<desc>Sixteen texture placements share one scale. A dark line tracks the original corner. Positive values favour Chart and negative values favour Linear.</desc>',
           '<rect width="1000" height="560" fill="#fcfbf6"/>',
           f'<g font-family="DejaVu Sans,sans-serif" fill="{ink}">']
    def text(a,b,s,size=16,anchor='start',color=ink,bold=False):
        svg.append(f'<text x="{a}" y="{b}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{s}</text>')
    text(32,42,'Which spatial products change the ranking?',25,bold=True)
    text(32,74,'Difference in mean squared response error × 1,000,000     ·     Linear minus Chart',17)
    text(32,113,'Original corner',16,color=ink,bold=True)
    text(210,113,'15 other placements',16,color='#627c88')
    text(500,113,'Above zero favours Chart',16,color=rust,bold=True)
    text(756,113,'Below favours Linear',16,color=sea,bold=True)
    for j in range(-2,3):
        v = j*cap/2
        h = y(v)
        color = '#596b70' if not j else '#d8dfdb'
        svg.append(f'<path d="M102 {h} H940" stroke="{color}" stroke-width="{2 if not j else 1}"/>')
        text(88,h+5,format(v,'.4g'),14,'end')
    for o in [*ORIGINS[1:],(0,0)]:
        focus = o==(0,0)
        r = data[o]
        pts = ' '.join(f'{x(i)},{y(v):.5f}' for i,v in enumerate(r))
        color = ink if focus else '#809ba6'
        svg.append(f'<polyline id="p{o[0]}{o[1]}" points="{pts}" stroke="{color}" stroke-width="{4 if focus else 1.5}" stroke-opacity="{1 if focus else .57}" fill="none"/>')
        for i,v in enumerate(r):
            fill = (sea if v<0 else rust if v>0 else ink) if focus else color
            svg.append(f'<circle cx="{x(i)}" cy="{y(v):.5f}" r="{7 if focus else 2.5}" fill="{fill}" stroke="#fcfbf6" stroke-width="{2 if focus else 0}"/>')
    for i,label in enumerate(('Centre','Site weights','Same block','All products')):
        text(x(i),465,label,17,'middle',bold=True)
        text(x(i),491,format(data[0,0][i],'+.5g'),16,'middle')
    text(32,535,'Analytic stamp at 8 s   ·   In-plane lights   ·   Last three columns use a 5 mm footprint',16)
    return '\n'.join(svg+['</g>','</svg>'])+'\n'


if __name__=='__main__':
    print(draw(parse((HERE/'coherence.txt').read_text().splitlines())),end='')
