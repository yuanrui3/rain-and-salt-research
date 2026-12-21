"""Response mixtures on one triangular face of the invented example."""
from math import sqrt
from fractions import Fraction as F
from xml.etree import ElementTree as ET


def figure():
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', width='1000',
                     height='448', viewBox='0 0 1000 448', role='img')
    ET.SubElement(svg,'title').text = 'A reversal inside a triangle of three roughness curves'
    ET.SubElement(svg,'desc').text = ('Five invented pairs. All three corners and all edges '
                                   'give a positive difference. Equal weights give a negative difference.')
    ink, grey, green, red = '#14323c','#405c65','#116659','#a43f24'
    def elem(kind,**attrs):
        return ET.SubElement(svg,kind,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def label(x,y,text,size=16,col=ink,align='start',bold=False):
        elem('text',x=x,y=y,fill=col,font_family='Arial, sans-serif',font_size=size,
             text_anchor=align,font_weight='bold' if bold else 'normal').text=text
    def line(x,y,u,v,col,width=1):
        elem('line',x1=x,y1=y,x2=u,y2=v,stroke=col,stroke_width=width)
    elem('rect',width=1000,height=448,fill='#fafbf8')
    label(32,40,'An ordering can reverse inside a triangle of mixtures',25,bold=True)
    label(32,68,'Five invented pairs. The sign compares mean squared drift in the second arm with the first.',17,grey)
    line(494,97,494,422,'#c6d7d3')
    label(32,112,'Where the slope falls',19,bold=True)
    label(32,137,'Each curve starts at 0.66 and ends at 0.18.',15,grey)
    for i,name in enumerate(['A','B','C','Equal']):
        y = 160 + i*66
        col = green if i<3 else red
        label(32,y+23,name,16,col,bold=True)
        line(100,y+36,452,y+36,'#bdcecc')
        points=[]
        for j in range(4):
            x = 100+88*j
            drop = int(j>i) if i<3 else j/3
            high = y+36*drop
            points.extend([f'{x},{high:.2f}',f'{x+88},{high:.2f}'])
            if i==3:
                label(x+44,425,format(.66-.48*drop,'.2f'),15,col,'middle')
        elem('polyline',points=' '.join(points),stroke=col,stroke_width=3,fill='none')
    label(526,112,'Sign of the difference',19,bold=True)
    label(526,137,'Every point mixes A, B and C in different proportions.',15,grey)
    x,y,r = 730,315,134
    dx = sqrt(3)*r/2
    elem('polygon',points=f'{x},{y-r} {x-dx:.4f},{y+r/2} {x+dx:.4f},{y+r/2}',
         stroke=green,stroke_width=2,fill='#d2ebe1')
    limit = F(25,64)-F(1,64)*F(9,24)**2
    ratio2 = (3*limit-1)/2
    assert 0 < ratio2 < F(1,4)
    radius = r*sqrt(ratio2)
    elem('circle',cx=x,cy=y,r=f'{radius:.4f}',stroke=red,stroke_width=2,fill='#fbc8b6')
    elem('circle',cx=x,cy=y,r=4,fill=red)
    for xx,yy,value in [(x,169,'A'),(x-dx,405,'B'),(x+dx,405,'C')]:
        label(xx,yy,value,17,green,'middle',True)
    label(730,370,'positive',15,green,'middle',True)
    line(731,315,847,315,red,1.5)
    label(855,310,'Equal mix',15,red,bold=True)
    label(855,331,'negative',15,red)
    line(730-radius,315,615,315,grey)
    label(606,320,'zero',15,grey,'end')
    return ET.tostring(svg,encoding='unicode')


if __name__ == '__main__':
    print(figure())
