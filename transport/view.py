"""Illustrate material versus spatial coordinates using only the archived fits."""
from pathlib import Path
from math import log10

HERE = Path(__file__).resolve().parent


def read():
    rows = {}
    for row in (HERE/'sheet.txt').read_text().splitlines()[3:]:
        site, family, *values, decision = row.split()
        rows[float(site),family] = tuple(map(float, values))
    return rows


def draw(rows):
    ink, muted, rule = '#173745', '#49616e', '#dae4e5'
    power, expo, fit = '#006d67', '#ab4c18', '#5e4e92'
    g = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="528" '
         'viewBox="0 0 1080 528" role="img" aria-labelledby="title desc">',
         '<title id="title">A fixed site receives a grain from closer to the impact</title>',
         '<desc id="desc">Illustration at 7.5 cm using the power fit, alongside eight comparisons '
         'of ignoring transport and switching fits. The sand sheet is hypothetical.</desc>',
         '<rect width="1080" height="528" fill="white"/>']

    def text(x, y, s, size=16, color=ink, strong=0, align='start'):
        g.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,sans-serif" '
                 f'font-size="{size}" font-weight="{700 if strong else 400}" '
                 f'text-anchor="{align}">{s}</text>')

    def line(x,y,a,b,col=rule,width=1):
        g.append(f'<path d="M{x} {y} L{a} {b}" fill="none" stroke="{col}" stroke-width="{width}"/>')

    def dot(x,y,col):
        g.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{col}"/>')

    text(26,38,'A grain moves. The measurement site stays fixed.',27,strong=1)
    text(26,68,'Calculated from two published displacement fits. The continuous sand sheet is an assumption.',17,muted)
    text(26,115,'At 7.5 cm from impact',20,strong=1)
    r, move, jac, _, s, a, b, *_ = rows[7.5,'power']
    text(26,142,'Power fit · schematic distances',15,muted)
    line(40,201,405,201,muted)
    line(308,177,308,225,muted)
    line(93,201,308,201,power,3)
    line(298,194,308,201,power,3)
    line(298,208,308,201,power,3)
    dot(93,201,power)
    text(93,230,f'{r:.3f} cm',15,power,1,'middle')
    text(93,250,'Grain starts',15,muted,0,'middle')
    text(316,248,'Fixed site',15,muted,0,'middle')
    text(201,187,f'{10*move:.2f} mm',16,power,1,'middle')
    text(26,304,'How far does the normal tilt?',18,strong=1)
    for i,(label,v) in enumerate([('Read the original grid', b),('Move the grain only',a),('Also adjust spacing',s)]):
        y = 340+40*i
        text(26,y,label,16)
        line(221,y-6,221+v*40,y-6,power if i==2 else muted,8)
        text(415,y,f'{v:.3f}°',16,ink,1,'end')
    line(444,94,444,456)
    text(472,115,'Difference in tilt at the same final site',20,strong=1)
    for x,col,label in [(478,power,'Omit motion, power'),(676,expo,'Omit motion, exp.'),(848,fit,'Change fit')]:
        dot(x,143,col)
        text(x+11,148,label,14)
    def y(value):
        return 190-50*log10(value)
    for k in range(5):
        v = 10**(-k)
        line(556,y(v),1047,y(v))
        text(544,y(v)+5,f'{v:g}°',14,muted,0,'end')
    for i,site in enumerate(sorted({key[0] for key in rows})):
        x = 578+i*64
        p, e = (rows[site,f] for f in ('power','exponential'))
        assert p[-1] == e[-1]
        for j,(v,col) in enumerate(((p[-2],power),(e[-2],expo),(p[-1],fit))):
            dot(x+(j-1)*13,round(y(v),3),col)
        text(x,417,f'{site:g}',14,ink,0,'middle')
    text(801,446,'Sites by radius (cm), equally spaced · log angle axis',15,muted,0,'middle')
    line(26,465,1050,465)
    text(26,497,'At 8 cm the two fits disagree about which difference is larger. At 13.5 cm all three differences are below 0.003°.',16)
    return '\n'.join(g+['</svg>'])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(draw(read()))
