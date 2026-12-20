"""Render signed changes using the three rounded coefficients in each archived row."""
from math import floor,log10,sqrt
from pathlib import Path
from xml.etree import ElementTree as ET


def diagram(data):
    lines = [s.split() for s in data[1:9]]
    svg = ET.Element('svg',width='1020',height='705',viewBox='0 0 1020 705',
                     xmlns='http://www.w3.org/2000/svg',role='img')
    ink,teal,grey = '#153349','#006965','#425e72'

    def draw(tag,**kw):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in kw.items()})

    def label(x,y,s,size=15,color=ink,bold=False,anchor='start'):
        draw('text',x=x,y=y,font_size=size,font_weight='bold' if bold else 'normal',
             font_family='Arial, sans-serif',fill=color,text_anchor=anchor).text=s

    def line(x,y,u,v,color=grey):
        draw('line',x1=x,x2=u,y1=y,y2=v,stroke=color,stroke_width=1)

    draw('title').text='How the material curve affects the drift ranking'
    draw('desc').text=('Each curve shows the change in mean squared roughness drift divided by A squared. '
                       'The results table gives the exact sign classification.')
    draw('rect',width=1020,height=705,fill='#f7faf9')
    label(25,37,'How the material curve affects the drift ranking',26,ink,True)
    label(25,67,'Above zero, the higher training weight gives more drift. Below zero, it gives less.',17)
    for idx in range(4):
        first,full = lines[2*idx:2*idx+2]
        assert first[:2]==full[:2] and first[6:]==full[6:]
        a,b,c = map(float,full[6:])
        def q(x):
            return a+x*(b+c*x)
        lo,hi = -8/11,8/3
        nodes = [lo,hi,0.,-.5]
        if c and lo<-b/(2*c)<hi:
            nodes.append(-b/(2*c))
        magnitude = max(abs(q(x)) for x in nodes)
        exponent = floor(log10(magnitude)) if magnitude else 0
        unit = 10.**exponent
        low = min([0.]+[q(x) for x in nodes])
        high = max([0.]+[q(x) for x in nodes])
        span = high-low or 1.
        base = 89+idx%2*501
        top = 148+idx//2*254
        def xx(k):
            return base+392*(k-lo)/(hi-lo)
        def yy(y):
            return top+9+133*(high-y)/span
        tag = 'Continuous' if first[1]=='continuous' else 'Eight-bit'
        group = 'all 164' if first[0]=='all' else 'omit pair 30'
        label(base-59,top-33,tag+'  ·  '+group,18,ink,True)
        label(base+392,top-33,'Q(k) in units of 10'+str(exponent).translate(str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹')),14,grey,False,'end')
        draw('rect',x=xx(-.5),y=top-6,width=xx(hi)-xx(-.5),height=164,fill='#e2f2ee')
        line(base,top-6,base,top+158)
        for h in (low,high):
            if abs(h)<.13*span:
                continue
            line(base,yy(h),base+392,yy(h),'#c8d8da')
            label(base-9,yy(h)+5,f'{h/unit:.2f}',14,grey,False,'end')
        line(base,yy(0),base+392,yy(0),ink)
        label(base-9,yy(0)+5,'0',14,ink,False,'end')
        for u,title in ((-.5,'−1/2'),(0.,'0'),(1.,'1'),(2.,'2'),(hi,'8/3')):
            line(xx(u),top+158,xx(u),top+163)
            label(xx(u),top+181,title,14,grey,False,'middle')
        line(base,top+158,base+392,top+158)
        mid = (lo+hi)/2
        ctrl = 2*q(mid)-(q(lo)+q(hi))/2
        draw('path',d=f'M {base} {yy(q(lo))} Q {xx(mid)} {yy(ctrl)} {xx(hi)} {yy(q(hi))}',
             fill='none',stroke=teal,stroke_width=3)
        draw('circle',cx=xx(0),cy=yy(a),r=4,fill=ink)
        if first[0]=='omit30' and first[1]=='continuous':
            root = (-b+sqrt(b*b-4*a*c))/(2*c)
            assert .9149<root<.9150
            draw('circle',cx=xx(root),cy=yy(0),r=5,fill='#9a421b')
            label(xx(root)-8,yy(0)-16,'k ≈ 0.915',15,'#913c14',True,'end')
    label(25,630,'Horizontal axis k = B/A − 1. The shaded region contains the nondecreasing laws. The dot marks a linear response.',16)
    label(25,660,'Q(k) is the difference in mean squared drift divided by A². Vertical scales differ across panels.',16,grey)
    label(25,684,'Curves use rounded coefficients. The sign tests use exact arithmetic.',15,grey)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(diagram(Path(__file__).with_name('ranking.txt').read_text().splitlines()))
