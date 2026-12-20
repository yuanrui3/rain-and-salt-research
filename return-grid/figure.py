"""UAT coarse-fit interpolation and the first three query points."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent


def render():
    rows = [s.split() for s in (HERE/'predictions.txt').read_text().splitlines()
            if s.startswith('UAT rounded convex ')]
    values = {int(row[6]):tuple(map(F,row[7:])) for row in rows}
    assert list(values) == [1,5,15,25,35]
    mid = {i:(a+b)/2 for i,(a,_,b) in values.items()}
    chosen = {i:v for i,(_,v,_) in values.items()}
    assert mid[5]-(5*mid[1]+2*mid[15])/7 == F(15,14)
    def rates(path):
        return (path[1]-path[5])/4, (path[5]-path[15])/10
    assert rates(mid)[0] < rates(mid)[1] and rates(chosen)[0] == rates(chosen)[1]

    svg = ET.Element('svg',width='1040',height='450',viewBox='0 0 1040 450',
                     role='img',xmlns='http://www.w3.org/2000/svg')
    ink,sub,rule = '#123446','#445f6e','#d1dddd'
    blue,amber = '#006b69','#a24415'
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def label(x,y,msg,size=15,align='start',color=ink,bold=False):
        draw('text',x=x,y=y,font_size=size,font_family='Arial, sans-serif',fill=color,
             text_anchor=align,font_weight='bold' if bold else 'normal').text=msg
    def line(x,y,a,b,color=rule,width=1):
        draw('line',x1=x,y1=y,x2=a,y2=b,stroke=color,stroke_width=width)
    draw('title').text='Allowable volume ranges and implied losses on the UAT plot'
    draw('desc').text=('The first three midpoints imply larger average losses in the second '
                       'interval. A single feasible reconstruction keeps the rate constant.')
    draw('rect',width=1040,height=450,fill='#f8faf9')
    label(28,40,'The middle of each range can give an impossible history',26,bold=True)
    label(28,68,'UAT plot with rounding allowed. The model requires average volume loss per pass to stay level or fall.',16,color=sub)
    line(540,97,540,393)
    label(28,119,'Possible volume at each return (L)',18,bold=True)
    label(568,119,'Implied loss per pass (L)',18,bold=True)
    X = lambda t: 90+(t-1)*12
    Y = lambda v: round(353-(float(v)-2010)*2.95,3)
    for value in (2020,2040,2060,2080):
        label(68,Y(value)+5,str(value),14,'end',sub)
        line(78,Y(value),516,Y(value))
    for t,(a,v,b) in values.items():
        x = X(t)
        line(x,Y(a),x,Y(b),'#99b1b7',10)
        draw('circle',cx=x,cy=Y(mid[t]),r=7,fill='#f8faf9',stroke=amber,stroke_width=2.5)
        draw('rect',x=x-4,y=Y(v)-4,width=8,height=8,fill=blue)
        label(x,370,str(t),14,'middle',sub)
    label(290,394,'Pass number',14,'middle',sub)
    for j,path in enumerate((mid,chosen)):
        y = 166+121*j
        color = amber if j==0 else blue
        label(569,y-7,('Separate midpoints','One feasible curve')[j],16,color=color,bold=True)
        for i,rate in enumerate(rates(path)):
            length = round(121*float(rate),3)
            yy = y+12+i*34
            label(569,yy+14,('Passes 1–5','Passes 5–15')[i],14,color=sub)
            draw('rect',x=671,y=yy,width=length,height=18,fill=color)
            label(683+length,yy+14,f'{float(rate):.3f}',15,color=color,bold=True)
    line(29,422,48,422,'#99b1b7',9)
    label(59,427,'Allowed range',14)
    draw('circle',cx=211,cy=422,r=6,fill='none',stroke=amber,stroke_width=2)
    label(225,427,'Midpoint',14)
    draw('rect',x=326,y=417,width=10,height=10,fill=blue)
    label(345,427,'Feasible choice',14)
    label(569,427,'These are model estimates from the five saved intervals.',14,color=sub)
    return ET.tostring(svg, encoding='unicode')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print(render())
