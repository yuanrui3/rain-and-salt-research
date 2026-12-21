"""Show paired gains and costs by sampling footprint for all layouts."""
from math import ceil,log10
from refine_table import HERE,ORIGINS,MATERIALS,parse


def delta(values,m,o,j):
    old = values[m,o,'Original']
    new = values[m,o,'Area']
    return (1000*(new[4+j]-old[4+j]),1000*(new[6+j]-old[6+j]))


def draw(values):
    dots = {(m,o,j):delta(values,m,o,j) for m in MATERIALS for o in ORIGINS for j in (0,1)}
    def scale(i):
        peak = max(abs(v[i]) for v in dots.values()) or 1.
        step = 10**(ceil(log10(peak))-1)
        return ceil(peak/step)*step
    sx,sy = scale(0),scale(1)
    ink,teal,orange = '#17353d','#006c69','#a53c0a'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="554" viewBox="0 0 1120 554">',
           '<title>Changes in lighting error after reassigning texture indices</title>',
           '<desc>Three panels share scales. Left favours Area for centre samples. Down favours Area for a 5 mm footprint. Each mark represents one placement and lighting group.</desc>',
           '<rect width="1120" height="554" fill="#fcfbf6"/>',
           f'<g font-family="DejaVu Sans,sans-serif" fill="{ink}">']
    def label(x,y,text,size=16,color=ink,bold=False,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{text}</text>')
    label(32,40,'Does lower error at 5 mm mean more error at the centre?',26,bold=True)
    label(32,73,'Change in lighting response RMS × 1,000   ·   Area minus Original   ·   Both use 672 bytes',17)
    label(32,109,'●  In-plane',16,teal,True)
    label(175,109,'◆  Off-plane',16,orange,True)
    label(337,109,'Dark outlines mark the original placement',16)
    label(747,109,'Lower left improves both',16,ink,True)
    for k,m in enumerate(MATERIALS):
        x0 = 220+354*k
        label(x0,154,m.capitalize(),19,ink,True,'middle')
        out.append(f'<rect x="{x0-134}" y="308" width="134" height="125" fill="#e4f1eb"/>')
        for t in (-1,0,1):
            x,y = x0+134*t,308-125*t
            c = '#728386' if not t else '#d1d9d5'
            out.append(f'<path d="M{x} 183 V433 M{x0-134} {y} h268" stroke="{c}"/>')
            label(x,461,format(sx*t,'.4g'),14,anchor='middle')
            label(x0-142,y+5,format(sy*t,'.4g'),14,anchor='end')
        for o in reversed(ORIGINS):
            for j in (1,0):
                a,b = dots[m,o,j]
                x,y = x0+134*a/sx,308-125*b/sy
                focus = o==(0,0)
                key = f'{m}-{o[0]}{o[1]}-{j}'
                out.append(f'<g id="{key}" transform="translate({x:.6f} {y:.6f})" opacity="{1 if focus else .68}" stroke="{ink if focus else "#fcfbf6"}" stroke-width="{2 if focus else .6}">')
                if j:
                    out.append(f'<path d="M0 -6 L6 0 L0 6 L-6 0 Z" fill="{orange}"/>')
                else:
                    out.append(f'<circle r="4.8" fill="{teal}"/>')
                out.append('</g>')
    label(560,502,'Centre error change   ·   Moving left favours Area',17,ink,True,'middle')
    label(560,533,'Vertical axis shows 5 mm error change. Moving down favours Area. Markers can overlap.',16,anchor='middle')
    return '\n'.join(out+['</g>','</svg>'])+'\n'


if __name__=='__main__':
    print(draw(parse((HERE/'refine.txt').read_text().splitlines())[0]),end='')
