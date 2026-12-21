"""Indexed byte counts for the registered pair of maps, from the twelve-second study."""
from fold_table import HERE,PRIMARY,TIMES,MAIN,parse


def draw(rows):
    ink = '#142f38'
    sea = '#026863'
    copper = '#a93f0c'
    blue = '#345388'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="610" viewBox="0 0 1000 610">',
           '<title>Lossless record sizes for a pair of normal maps</title>',
           '<desc>Each row compares the same source bytes at one visit. Shaded rows form the primary comparison. Smaller is better.</desc>',
           '<rect width="1000" height="610" fill="#fafbf7"/>',
           f'<g font-family="DejaVu Sans, sans-serif" fill="{ink}">']
    def label(x,y,s,size=15,align='start',color=ink,heavy=False):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" fill="{color}" font-weight="{700 if heavy else 400}">{s}</text>')
    def box(x,y,w,h,color):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')
    label(28,41,'Storage for both sides of a stamp',26,heavy=True)
    label(28,73,'Bytes for a pair of normal maps including one four-byte offset. The four shaded visits determine the result.',16)
    for j,t in enumerate(TIMES):
        if t in MAIN:
            box(22,121+j*44,956,43,'#e7efeb')
    for value in (0,120,240,360,480):
        label(130+value,109,str(value),14,'middle')
        box(130+value,118,1,400,'#c1d0d0')
    label(48,109,'Time',14)
    names = ['Independent','DEFLATE','Four modes']
    for k,(name,color) in enumerate(zip(names,[blue,copper,sea],strict=True)):
        label(706+105*k,109,name,14,'middle',color,True)
    for j,t in enumerate(TIMES):
        i,_,b,z,*_ = rows[(t,)+PRIMARY]
        y = 141+44*j
        label(81,y+6,f'{t} s',16,'end',heavy=t in MAIN)
        for k,(x,color) in enumerate(zip((i,z,b),(blue,copper,sea),strict=True)):
            box(130,y-12+k*9,x,6,color)
            label(706+105*k,y+6,str(x),16,'middle',color,True)
    label(28,551,'All methods recover the same 476 bytes. Storing them directly with an offset takes 480 bytes.',16,heavy=True)
    label(28,581,'One synthetic surface  ·  Analytic material  ·  Linear coordinates  ·  Split transform  ·  Outgoing edges',15)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(parse((HERE/'fold.txt').read_text().splitlines())))
