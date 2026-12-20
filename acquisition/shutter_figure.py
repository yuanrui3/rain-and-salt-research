"""Compare the two fixed targets over the full exposure range."""
from math import ceil
from xml.etree import ElementTree as ET
import numpy as np


def figure(output):
    curves = {}
    for mode,(ref,sensor,_) in output.items():
        knots = sorted({*np.linspace(0,120,241),*sensor.edges,
                        *(h for _,h in sensor.extrema(ref))})
        values = np.array([sensor.average(h) for h in knots])
        curves[mode] = (knots,[1e3*np.sqrt(np.mean((values-t)**2,axis=1))
                               for t in (ref,sensor.average(0))])
    top = max(.4,ceil(10*max(max(v) for _,ys in curves.values() for v in ys))/10)
    top = ceil(top/.4)*.4
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='1000',height='456',
                     viewBox='0 0 1000 456',role='img')
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    ink,muted,teal,orange = '#16364a','#456174','#007570','#b45315'
    def label(x,y,s,size=14,align='start',bold=False,color=ink):
        draw('text',x=x,y=y,font_size=size,text_anchor=align,fill=color,
             font_family='Arial, sans-serif',font_weight='bold' if bold else 'normal').text=s
    def line(x,y,u,v,c,width=1,dash='none'):
        draw('line',x1=x,y1=y,x2=u,y2=v,stroke=c,stroke_width=width,stroke_dasharray=dash)
    draw('title').text = 'Measuring the schedule effect over a finite exposure'
    draw('desc').text = ('Each panel compares the same integrated measurement to two '
                         'instantaneous targets. Dots show the prescribed 120-second exposure.')
    draw('rect',width=1000,height=456,fill='#f9faf8')
    label(32,37,'How exposure time affects the measured ice response',24,bold=True)
    label(32,62,'RMS error × 1,000 over 16 fixed sites and four simultaneous lights',15,color=muted)
    for x,c,dash,text in ((32,teal,'none','Against continuous frost'),
                          (301,orange,'7 4','Against eight-bit frost')):
        line(x,89,x+32,89,c,3,dash)
        label(x+43,94,text)
    draw('circle',cx=569,cy=89,r=4,fill=ink)
    label(584,94,'Primary exposure')
    for i,(mode,name) in enumerate((('reference','Analytic material'),('neural','Neural material'))):
        left = 70+482*i
        def x(h):
            return left+h*3.4
        def y(v):
            return 358-v*203/top
        label(left,133,name,18,bold=True)
        for v in np.linspace(0,top,5):
            line(left,y(v),x(120),y(v),'#d3dddf')
            label(left-11,y(v)+5,f'{v:.1f}',13,'end',color=muted)
        for h in (0,30,60,90,120):
            label(x(h),381,str(2*h),13,'middle',color=muted)
        line(x(60),155,x(60),358,'#9bacb3',1,'3 4')
        knots,series = curves[mode]
        for values,color,dash in zip(series,(teal,orange),('none','7 4')):
            points = ' '.join(f'{x(h):.2f},{y(v):.2f}' for h,v in zip(knots,values,strict=True))
            draw('polyline',points=points,fill='none',stroke=color,stroke_width=2.8,
                 stroke_dasharray=dash,stroke_linejoin='round')
            draw('circle',cx=x(60),cy=f'{y(values[knots.index(60)]):.2f}',r=5,
                 fill=color,stroke='white',stroke_width=1.5)
        label(x(60),409,'Full exposure (seconds)',14,'middle')
    label(32,440,'Both targets use the centre instant. The exposure averages light after rounding frost to eight bits.',14,color=muted)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    from finite import measure
    from finite_check import check
    data = measure()
    check(*data)
    print(figure(data[-1]))
