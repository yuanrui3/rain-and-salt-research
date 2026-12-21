"""Small multiples for the primary origin sweep, on one common colour scale."""
from decimal import Decimal as D
from block_table import GROUPS,ORIGINS,HERE,parse,sign


def draw(data):
    case = ('8','analytic')
    delta = {}
    for k in GROUPS:
        for o in ORIGINS:
            delta[k,o] = 1000*(data[2][case,'Linear',o,k][2]-data[2][case,'Chart',o,k][2])
    peak = max(abs(v) for v in delta.values())
    ink,teal,orange = '#182f37','#00645c','#a0390a'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1110" height="510" viewBox="0 0 1110 510">',
             '<title>Effect of layout on the error in a stamp response</title>',
             '<desc>Each square is one offset on a four by four grid. Negative means less error with a mean and half difference. The outlined cell is the reference layout.</desc>',
             '<rect width="1110" height="510" fill="#fcfbf6"/>',
             f'<g font-family="DejaVu Sans, sans-serif" fill="{ink}">']
    def text(x,y,label,size=15,anchor='start',color=ink,bold=False):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{700 if bold else 400}">{label}</text>')
    text(30,42,'Does moving the texture change which method wins?',26,bold=True)
    text(30,74,'Error in the signed light response, Linear minus Chart, multiplied by 1,000. Both methods store 672 bytes.',17)
    text(30,110,'Negative values favour Linear',16,color=teal,bold=True)
    text(333,110,'Positive values favour Chart',16,color=orange,bold=True)
    text(630,110,'Darker shading means a larger difference.',16)
    for j,(width,group) in enumerate(GROUPS):
        x0 = 47+268*j
        name = ('Centre' if width=='0' else '5 mm')+'  ·  '+('in plane' if group=='plane' else 'off plane')
        text(x0+118,154,name,17,'middle',bold=True)
        for i in range(4):
            text(x0+29+59*i,184,str(i),14,'middle')
            text(x0-16,222+48*i,str(i),14,'middle')
        for x,y in ORIGINS:
            v = delta[(width,group),(x,y)]
            flag = sign(v/1000)
            colour = {'win':teal,'loss':orange,'tie':ink}[flag]
            opacity = .08 if flag=='tie' else .12+.88*float(abs(v)/peak)**.65
            a,b = x0+59*x,192+48*y
            outline = ink if x+y==0 else 'none'
            parts.append(f'<rect x="{a}" y="{b}" width="57" height="46" fill="{colour}" fill-opacity="{opacity:.4f}" stroke="{outline}" stroke-width="3"/>')
            s = 'tie' if flag=='tie' else f'{v:+.3f}'.replace('-','−')
            text(a+29,b+28,s,13,'middle','#ffffff' if opacity>.65 else ink,True)
    text(30,424,'Columns shift the patch right by 0–3 texels. Rows shift it down by 0–3. The outline marks the original placement.',16)
    text(30,456,'The physical sites and roughness stay fixed. Only the placement in the block grid changes.',16)
    text(30,487,'Analytic stamp at eight seconds  ·  Two normal maps  ·  CPU model of BC5 compression',15,bold=True)
    return '\n'.join(parts+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(parse((HERE/'block.txt').read_text().splitlines())))
