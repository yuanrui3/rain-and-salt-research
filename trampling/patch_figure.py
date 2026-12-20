"""Two clocks of recovery and cancellation in the first normalized loss."""
from xml.etree import ElementTree as ET
from patch import CLOCKS,HISTORIES,SITE_WEIGHTS,channels


def figure():
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='1000',height='455',
                     viewBox='0 0 1000 455',role='img')
    ink,subtle,rule = '#153548','#425d6c','#c9d6d6'
    colors = ('#006a66','#a9471a')
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def label(x,y,text,size=15,align='start',color=ink,bold=False):
        draw('text',x=x,y=y,text_anchor=align,fill=color,font_size=size,
             font_weight='bold' if bold else 'normal',font_family='Arial, sans-serif').text=text
    def line(x1,y1,x2,y2):
        draw('line',x1=x1,y1=y1,x2=x2,y2=y2,stroke=rule,stroke_width=1.5)
    draw('title').text='The visit timing changes both sites but leaves the patch mean unchanged'
    draw('desc').text=('At A the first loss decreases by 3/62. At B it increases by 24/62. '
                       'A has eight times the weight, so its negative contribution cancels B.')
    draw('rect',width=1000,height=455,fill='#f8faf9')
    label(30,39,'Different visit times, identical patch averages',26,bold=True)
    label(30,66,'Each dot is one pass over both sites. The recovery intervals stay fixed.',16,color=subtle)
    line(507,94,507,403)
    label(30,111,'When the passes happen',19,bold=True)
    label(534,111,'Change in the first loss',19,bold=True)
    x = lambda j:158+74*j
    for j in range(5):
        line(x(j),148,x(j),360)
        label(x(j),382,str(j),14,'middle',subtle)
    label(x(2),402,'Visit',14,'middle',subtle)
    for j,key in enumerate(('batch','spaced')):
        y = 182+71*j
        label(30,y+5,key.title(),16,bold=True)
        for t in range(5):
            n = HISTORIES[key].count(t)
            for i in range(n):
                draw('circle',cx=x(t),cy=y+13*(i-(n-1)/2),r=5.6,fill=ink)
    for j,clock in enumerate(CLOCKS):
        y = 301+36*j
        label(30,y+5,('A recovers','B recovers')[j],15,color=colors[j],bold=True)
        for i,r in enumerate(clock):
            if r<1:
                draw('rect',x=x(i)+2,y=y-7,width=70,height=14,rx=3,fill=colors[j])
    label(534,137,'Spaced minus batch, normalized units',14,color=subtle)
    left,right = [channels(HISTORIES[k]) for k in ('batch','spaced')]
    diff = [b[0]-a[0] for a,b in zip(left,right,strict=True)]
    contributions = [v*w for v,w in zip(diff,SITE_WEIGHTS,strict=True)]
    assert sum(contributions)==0
    for k,values in enumerate((diff,contributions)):
        y = 179+125*k
        label(534,y,('At each site','After weighting')[k],16,bold=True)
        line(711,y+9,711,y+88)
        for j,v in enumerate(values):
            cy = y+30+35*j
            end = 711+450*float(v)
            label(534,cy+5,('A','B')[j]+('' if k==0 else ' × '+str(SITE_WEIGHTS[j])),
                  15,color=colors[j],bold=True)
            draw('rect',x=min(end,711),y=cy-9,width=abs(end-711),height=18,fill=colors[j])
            label(end+(-8 if v<0 else 8),cy+5,f'{float(v):+.3f}',14,
                  'end' if v<0 else 'start',colors[j],True)
    label(30,438,'Both sites change. Their weighted contributions cancel exactly. Values on the bars are rounded.',15,color=subtle)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(figure())
