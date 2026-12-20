"""Equal-scale detail of the feasibility disks in fourth-harmonic coordinates."""
from math import degrees, radians
import xml.etree.ElementTree as ET

from phase import U,center,critical,midpoint


def draw():
    svg = ET.Element('svg',width='1080',height='510',viewBox='0 0 1080 510',
                     xmlns='http://www.w3.org/2000/svg',role='img')
    ink,grey,blue,orange = '#14364a','#435e70','#036893','#ae4d13'
    def add(tag,**kwargs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in kwargs.items()})
    def text(x,y,words,size=16,color=ink,bold=False,anchor='start'):
        add('text',x=x,y=y,font_size=size,font_weight='bold' if bold else 'normal',
            text_anchor=anchor,font_family='Arial, sans-serif',fill=color).text=words
    add('title').text='When a stable reference can resolve the sign of a change'
    add('desc').text=('The earlier blue disk stays fixed. Rotating the later orange disk '
                      'towards it allows first contact and then both orderings along a ray.')
    add('rect',width=1080,height=510,fill='#f8fbfa')
    text(32,39,'How much can the alignment change before a tie is possible?',25,bold=True)
    text(32,73,'Each disk contains the possible readings at one visit. The dashed ray starts at the origin, off the left edge.',17,grey)
    text(32,108,'First visit',16,blue,True)
    text(144,108,'Second visit after correcting for rotation',16,orange,True)
    text(1040,108,'Same scale in all panels',15,grey,anchor='end')
    for j,(delta,label,decision) in enumerate((
        (0.,'No rotation','Increase required'),
        (critical(),'First contact','Tie possible'),
        (radians(.12),'Beyond contact','Either order possible'))):
        cx = 185+355*j
        text(cx,151,label,19,bold=True,anchor='middle')
        text(cx,177,f'{degrees(delta):.8f}°' if j==1 else f'{degrees(delta):g}°',
             16,grey,anchor='middle')
        def X(x):
            return round(cx+56*(x-40.5),3)
        def Y(y):
            return round(307-56*(y-.9),3)
        u,v = midpoint(delta)
        for (x,y),color in ((U,blue),(center(delta),orange)):
            add('circle',cx=X(x),cy=Y(y),r=56,stroke=color,stroke_width=1.7,
                fill=color,fill_opacity=.16)
            add('circle',cx=X(x),cy=Y(y),r=3,fill=color)
        add('line',x1=X(38),x2=X(43),y1=Y(38*v/u),y2=Y(43*v/u),
            stroke=ink,stroke_width=1.3,stroke_dasharray='6 5')
        if j:
            add('circle',cx=X(u),cy=Y(v),r=3.5,fill=ink)
        text(cx,447,decision,18,bold=True,anchor='middle')
    text(32,486,'Constructed example. Angles describe physical rotation. The fourth harmonic rotates four times as far.',16,grey)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(draw())
