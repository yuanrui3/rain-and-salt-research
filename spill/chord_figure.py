"""Illustrate normalization of opposite slopes and one archived centered bound."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET


def diagram():
    data = Path(__file__).with_name('chord.txt').read_text().splitlines()
    row, = [s.split() for s in data if s.startswith('centered 1/2 normal ')]
    previous,product,final,cap,probe = map(float,row[3:8])
    assert 0<probe<final<product<previous<cap
    ink,slate,teal,orange = '#153044','#455e6e','#006b6c','#9b461e'
    svg = ET.Element('svg',width='1000',height='456',viewBox='0 0 1000 456',
                     role='img',xmlns='http://www.w3.org/2000/svg')

    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

    def text(x,y,s,size=16,color=ink,bold=False,anchor='start'):
        draw('text',x=x,y=y,font_size=size,fill=color,font_family='Arial, sans-serif',
             font_weight='bold' if bold else 'normal',text_anchor=anchor).text=s

    def line(x,y,u,v,color,width=1):
        draw('line',x1=x,y1=y,x2=u,y2=v,stroke=color,stroke_width=width)

    draw('title').text='The product accounts for most of the reduction in the normal bound'
    draw('desc').text=('Opposite slopes at height one project onto a unit circle. '
                       'At d equal to one half the centered bound falls from 0.4835 to '
                       '0.3160 with the product, then to 0.3121 with the chord formula.')
    draw('rect',width=1000,height=456,fill='#f7faf9')
    text(25,38,'From slope differences to unit normals',25,bold=True)
    text(25,68,'The two slopes below are opposite. Their normalized tips lie on the unit circle.',16,slate)
    ox,oy,r = 189,370,244
    edge = oy-(r*r-154*154)**.5
    draw('path',d=f'M 35 {edge} A 244 244 0 0 1 343 {edge}',fill='none',stroke='#9bb7bf',stroke_width=2)
    half = .29
    dx,dy = r*half/hypot(1,half),r/hypot(1,half)
    for sign in (-1,1):
        line(ox,oy,ox+sign*r*half,oy-r,slate,2)
    line(ox-r*half,oy-r,ox+r*half,oy-r,orange,3)
    text(ox,109,'Slope distance s',16,orange,True,'middle')
    line(ox-dx,oy-dy,ox+dx,oy-dy,teal,4)
    for sign in (-1,1):
        draw('circle',cx=ox+sign*dx,cy=oy-dy,r=5,fill=teal)
    text(ox,162,'Chord',15,teal,True,'middle')
    draw('circle',cx=ox,cy=oy,r=4,fill=ink)
    text(ox,398,'Origin',15,slate,anchor='middle')
    text(24,434,'Illustration at s = 0.58',15,slate)
    line(366,91,366,429,'#cad9db')
    text(394,109,'Centered normal bound at d = 1/2',20,bold=True)
    l = 557
    for i,(label,val,color) in enumerate([('Original',previous,slate),('Product',product,orange),
                                          ('Product + chord',final,teal),('Largest probe',probe,ink)]):
        y = 143+i*60
        text(394,y+18,label,16)
        draw('rect',x=l,y=y,width=val*663,height=23,fill=color,rx=3)
        text(l+val*663+9,y+18,f'{val:.6f}',16,color,True)
    text(394,390,'All bars start at zero. The probe is the largest sampled distance.',16,slate)
    text(394,416,'The other bars are upper bounds on the same material response.',16,slate)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(diagram())
