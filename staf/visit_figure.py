"""Two diffuse explanations on one conic. No capture data."""
from fractions import Fraction as F
from math import acos, degrees, sqrt
from xml.etree import ElementTree as ET


def diagram():
    root = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='1000',
                      height='480',viewBox='0 0 1000 480',role='img')
    ET.SubElement(root,'title').text = 'Six lighting directions on one conic'
    ET.SubElement(root,'desc').text = ('Both explanations have the same observations. '
        'Their normal changes differ. The axial lamp breaks the ambiguity.')
    ink,grey,green,red,blue = '#153543','#49616c','#00695b','#983d19','#384d9a'
    def add(tag,**args):
        return ET.SubElement(root,tag,{k.replace('_','-'):str(v) for k,v in args.items()})
    def label(x,y,s,size=16,color=ink,bold=False,align='start'):
        add('text',x=x,y=y,fill=color,font_family='Arial, sans-serif',font_size=size,
            font_weight='bold' if bold else 'normal',text_anchor=align).text=s
    def line(x,y,u,v,c=grey):
        add('line',x1=x,y1=y,x2=u,y2=v,stroke=c,stroke_width=1)
    add('rect',width=1000,height=480,fill='#fafbf8')
    label(28,39,'Six lamps, twelve identical readings, two different changes in angle',24,bold=True)
    label(28,67,'Invented directions under diffuse lighting. Each lamp has one unknown gain shared by the two visits.',16,grey)
    line(480,90,480,450,'#c8d5d7')
    x,y,r = 230,270,132
    label(x,106,'Ray coordinates (x/z, y/z)',17,grey,align='middle')
    line(x-r-20,y,x+r+20,y,'#c8d5d7')
    line(x,y-r-20,x,y+r+20,'#c8d5d7')
    add('circle',cx=x,cy=y,r=r,stroke=grey,stroke_width=2,fill='none')
    for a,b,c in [(-3,4,5),(-4,3,5),(-5,12,13)]:
        for sign in (-1,1):
            add('circle',cx=f'{x+r*a/c:.4f}',cy=f'{y+sign*r*b/c:.4f}',r=6,fill=green)
    label(24,264,'Six',16,green,True)
    label(24,284,'lamps',16,green,True)
    add('rect',x=x-6,y=y-6,width=12,height=12,fill=ink)
    label(x+14,y-12,'Axial lamp',15)
    for px,py,color in ((x+r,y,red),(x,y+r,blue)):
        add('polygon',points=f'{px},{py-9} {px+9},{py} {px},{py+9} {px-9},{py}',fill=color)
    label(379,275,'a × b',17,red,True)
    label(230,435,'u × w',17,blue,True,'middle')
    label(510,112,'Angle between the two visit normals',19,bold=True)
    for j,(name,value,col) in enumerate([('a and b',F(8,9),red),('u and w',F(49,57),blue)]):
        angle = degrees(acos(sqrt(value)))
        center = 155 + 47*j
        label(510,center+5,name,16,col,True)
        add('rect',x=603,y=center-8,width=f'{angle*12:.3f}',height=16,fill=col)
        label(603+angle*12+12,center+5,f'{angle:.2f}°',16,col,True)
    label(510,255,'Location of a seventh lamp',19,bold=True)
    for j,s in enumerate(['On the circle, the ambiguity can persist.',
                          'At the center, the axial lamp separates the pairs.',
                          'Just inside the circle, exact separation can be',
                          'too small to measure.']):
        label(510,291+27*j,s,16,grey)
    label(510,410,'The diamonds mark cross products of the two',15)
    label(510,432,'normals in each explanation. Both lie on the circle.',15)
    return ET.tostring(root,encoding='unicode')


if __name__ == '__main__':
    print(diagram())
