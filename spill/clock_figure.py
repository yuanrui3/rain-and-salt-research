"""Parallel strips enclosing a single four-tick history, in clock coordinates."""
from fractions import Fraction as F
from itertools import accumulate
from xml.etree import ElementTree as ET

from clock_fit import solve


def diagram():
    rates,clock = (2,0,0,2),(1,1,1,1)
    scale,loss = solve(rates,clock)
    assert (scale,loss)==(F(2,3),F(4,3))
    points = list(zip(accumulate(clock,initial=0),accumulate(rates,initial=0),strict=True))
    svg = ET.Element('svg',width='990',height='536',viewBox='0 0 990 536',
                     role='img',xmlns='http://www.w3.org/2000/svg')
    ink,muted = '#133347','#425e70'

    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

    def text(x,y,msg,size=16,colour=ink,bold=False,anchor='start'):
        draw('text',x=x,y=y,font_size=size,fill=colour,text_anchor=anchor,
             font_family='Arial, sans-serif',font_weight='bold' if bold else 'normal').text=msg

    draw('title').text='Matching the endpoint leaves more room for error between visits'
    draw('desc').text=('Accumulated loss rises from 0 to 2, stays at 2 for two ticks and ends at 4. '
                       'Parallel strips with slopes 1 and 2/3 enclose the same five points. '
                       'Their vertical spans are 2 and 4/3 respectively.')
    draw('rect',width=990,height=536,fill='#f7faf9')
    text(25,37,'A perfect total can hide a worse error between visits',25,bold=True)
    text(25,65,'Each dot marks the accumulated drying loss at a tick. The shaded strip encloses all five dots.',16,muted)
    for index,a in enumerate((F(1),scale)):
        x0 = 69+475*index
        colour,shade = [('#9f411c','#f7e1cf'),('#006e70','#c7e6e2')][index]
        gap = [y-a*x for x,y in points]
        low,high = min(gap),max(gap)
        span = high-low
        text(x0-31,107,['Match the total','Minimize the worst interval'][index],19,colour,True)
        text(x0-31,133,f'Scale {a}    ·    Worst log error {span}',16,ink)
        def xy(x,y):
            return int(x0+87*x),int(373-43*y)
        def pairs(vertices):
            return ' '.join(f'{x},{y}' for x,y in vertices)
        corners = [xy(x,a*x+r) for x,r in ((0,low),(4,low),(4,high),(0,high))]
        draw('polygon',points=pairs(corners),fill=shade)
        for i in range(5):
            x,y = xy(i,i)
            draw('line',x1=x0,x2=x0+348,y1=y,y2=y,stroke='#c7d4db')
            text(x0-13,y+5,str(i),14,muted,anchor='end')
            text(x,439,str(i),14,muted,anchor='middle')
        for j in (0,2):
            draw('polyline',points=pairs(corners[j:j+2]),fill='none',stroke=colour,stroke_width=2)
        draw('polyline',points=pairs([xy(x,y) for x,y in points]),fill='none',stroke=ink,stroke_width=2)
        for x,y in points:
            if x==2:
                continue
            cx,cy = xy(x,y)
            draw('circle',cx=cx,cy=cy,r=5,fill=ink)
        top = xy(2,2*a+high)[1]
        bottom = xy(2,2*a+low)[1]
        x = x0+174
        draw('line',x1=x,y1=top,x2=x,y2=bottom,stroke=colour,stroke_width=3)
        for edge in (top,bottom):
            draw('line',x1=x-7,y1=edge,x2=x+7,y2=edge,stroke=colour,stroke_width=3)
        text(x+13,top+21,str(span),16,colour,True)
        draw('circle',cx=x,cy=xy(2,2)[1],r=5,fill=ink)
        text(x,466,'Reference clock',15,muted,anchor='middle')
    text(25,510,'The vertical span equals the largest error over any reset and return times. The two panels use the same data.',16,muted)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(diagram())
