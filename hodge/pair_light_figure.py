"""Display the prespecified eight-second comparison without dropping any lamp."""
from math import log10, floor
from pair_light_decisions import HERE, parse, GROUPS, LAMPS, WIDTHS


def scale(limit):
    if limit==0:
        return 1.
    base = 10**floor(log10(limit))
    return next(base*v for v in (1,1.25,1.5,2,2.5,3,4,5,6,8,10) if base*v>=limit)


def draw(data):
    def loss(mode,w,k):
        return data[8,'analytic',mode,w,k][2]*1000

    def delta(w,k):
        return loss('Linear',w,k)-loss('Chart',w,k)

    groups = [(w,k) for k in GROUPS for w in WIDTHS]
    highest = scale(max(loss(mode,w,k) for w,k in groups for mode in ('Linear','Chart')))
    span = scale(max(abs(delta(w,k)) for w in WIDTHS for k in LAMPS))
    left = '#137667'
    right = '#aa5228'
    gray = '#657e83'
    dark = '#173443'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="650" viewBox="0 0 1200 650">',
           '<title>Eight seconds after the start of the drying film replay</title>',
           '<desc>Left, absolute errors in the change in synthetic intensity averaged over lamp groups. Right, Linear minus Chart for each lamp and sampling width.</desc>',
           '<rect width="1200" height="650" fill="#faf9f3"/>','<g font-family="Arial,sans-serif">']

    def label(x,y,s,size=16,weight=400,color=dark,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{s}</text>')

    def dot(x,y,col,filled):
        svg.append(f'<circle cx="{x:.3f}" cy="{y}" r="5.7" fill="{col if filled else "#faf9f3"}" stroke="{col}" stroke-width="2.1"/>')

    def path(x,y,X,Y,col,width=1):
        svg.append(f'<path d="M{x:.3f} {y}L{X:.3f} {Y}" stroke="{col}" stroke-width="{width}"/>')

    label(45,50,'How much of the stamp’s light response survives compression?',29,700)
    label(45,84,'Analytic film at 8 s   /   Two normal maps in 476 bytes   /   RMS error in the signed intensity change × 1,000',18)
    path(45,110,1155,110,gray)
    label(45,148,'Error by lamp group',22,700)
    label(45,179,'Smaller bars mean a closer match.',16)
    label(633,148,'Difference for each lamp',22,700)
    label(633,179,'Left of zero favours Linear. Right favours Chart.',16)
    for i in range(5):
        x = 203+86*i
        path(x,215,x,506,'#d9e1de')
        label(x,531,f'{highest*i/4:.3g}',14,400,gray,'middle')
        x = 755+91*i
        path(x,215,x,506,gray if i==2 else '#d9e1de',1.5 if i==2 else 1)
        label(x,531,f'{span*(i-2)/2:.3g}',14,400,gray,'middle')
    for i,(w,k) in enumerate(groups):
        y = 244+76*i
        label(45,y,'Planar' if k=='plane' else 'Off-plane',17,700)
        label(45,y+21,'Point' if not w else '5 mm square',15,400,gray)
        for j,(mode,col) in enumerate((('Chart',right),('Linear',left))):
            value = loss(mode,w,k)
            bar = 344*value/highest
            svg.append(f'<rect x="203" y="{y-16+21*j}" width="{bar:.3f}" height="16" fill="{col}"/>')
    for i,k in enumerate(LAMPS):
        y = 226+i*23+(14 if i>=8 else 0)
        label(634,y+5,('Plane ' if i<8 else 'Other ')+k,15)
        a,b = [937+182*delta(w,k)/span for w in WIDTHS]
        path(a,y-4,b,y+4,gray)
        dot(a,y-4,dark,True)
        dot(b,y+4,dark,False)
    for x,txt,col in [(51,'Chart, separate branches',right),(313,'Linear, mean and change',left)]:
        dot(x,571,col,True)
        label(x+14,577,txt,16)
    for x,txt,solid in [(640,'Point sample',True),(843,'5 mm square',False)]:
        dot(x,571,dark,solid)
        label(x+14,577,txt)
    label(45,624,'Both methods use the same roughness and the same 165 sites. These synthetic light probes do not measure human visibility.',16,400,gray)
    return '\n'.join(svg+['</g>','</svg>'])


if __name__ == '__main__':
    print(draw(parse((HERE/'pair_light.txt').read_text().splitlines())[1]))
