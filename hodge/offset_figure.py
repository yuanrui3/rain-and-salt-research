"""Draw two registered cross sections and their local shading."""
from offsets import fields, increments, shading


def draw():
    a,b = fields()
    ink = '#173641'
    grey = '#50636a'
    colours = ('#116c73','#b2461a')
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="494" viewBox="0 0 920 494">',
           '<title>Same slope histograms, different shading at fixed sites</title>',
           '<desc>Two 32-sample profiles share all signed increment histograms but change the normal at 16 of 31 intervals. Grey bars show right-light response.</desc>',
           '<rect width="920" height="494" fill="#fcfcf9"/>',
           '<g font-family="Arial, sans-serif">']

    def label(x,y,s,size=14,colour=grey,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" fill="{colour}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')

    label(32,39,'Identical slope histograms can hide a change in shading',25,ink,700)
    label(32,65,'All 31 offsets agree. The profiles differ at fixed locations along the same line.',16)
    ox, dx, floor = 125,24,221
    for k in range(5):
        y = floor-30*k
        out.append(f'<path d="M {ox} {y} h 744" stroke="#d6e0df"/>')
        label(108,y+5,str(k),14,grey,400,'end')
    label(32,150,'Height',14,ink,700)
    label(32,169,'in ticks')
    for h,c in zip((b,a),colours[::-1]):
        points = ' '.join(f'{ox+i*dx},{floor-v*30}' for i,v in enumerate(h))
        dash = ' stroke-dasharray="7 5"' if h==b else ''
        out.append(f'<polyline points="{points}" stroke="{c}" fill="none" stroke-width="3" stroke-linejoin="round"{dash}/>')
    for i in (0,4,8,12,16,20,24,28,31):
        label(ox+i*dx,243,str(i),13,grey,400,'middle')
    label(125,271,'A    original',15,colours[0],700)
    label(264,271,'B    dashed',15,colours[1],700)
    label(869,271,'Sample index',14,grey,400,'end')
    for row,h in enumerate((a,b)):
        y = 298+row*38
        label(100,y+21,'AB'[row],17,colours[row],700,'end')
        values = dict(shading(h))['right']
        for i,(intensity,) in enumerate(values):
            v = round(255*intensity)
            out.append(f'<rect x="{ox+i*dx}" y="{y}" width="24" height="31" fill="rgb({v},{v},{v})" stroke="#d6e0df"/>')
    label(100,401,'Changed',14,ink,700,'end')
    for i,(s,t) in enumerate(zip(increments(a),increments(b))):
        if s!=t:
            out.append(f'<circle cx="{ox+i*dx+12}" cy="396" r="5" fill="#973c16"/>')
    label(32,445,'Each strip shows diffuse response to a light from the right. White means 1 and black means 0.',15,ink)
    label(32,470,'Dots mark 16 of 31 intervals with different normals. Height is exaggerated for clarity.',15,grey)
    return '\n'.join(out+['</g>','</svg>'])


if __name__ == '__main__':
    print(draw())
