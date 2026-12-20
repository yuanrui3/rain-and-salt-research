"""Illustrate two fixed increasing curves and their measured ranking reversal."""
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent


def examples(lines):
    output = []
    for end,index in (('max',19),('min',18)):
        row = lines[index].split()
        assert row[:4]==['all','continuous','either',end]
        q,k,t,a,b,x,y,d = map(float,row[4:])
        assert (a,b)==(.18,.66) and abs(k-(b/a-1))<1e-12
        assert abs(y-x-d)<1e-15 and abs(y*y-x*x-q*a*a)<1e-18
        assert 0<x<.0005 and 0<y<.0005 and (d>0)==(end=='max')
        output.append((t,a,b,x*1e6,y*1e6,d*1e6))
    assert output[0][0]<output[1][0]
    return output


def diagram(lines):
    pairs = examples(lines)
    svg = ET.Element('svg',width='1030',height='490',viewBox='0 0 1030 490',
                     xmlns='http://www.w3.org/2000/svg',role='img')
    ink,grey,rule = '#163448','#496175','#cad8df'
    colors = ('#00685d','#9e4217')

    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})

    def text(x,y,words,size=16,color=ink,anchor='start',bold=False):
        draw('text',x=x,y=y,fill=color,font_family='Arial, sans-serif',font_size=size,
             font_weight='bold' if bold else 'normal',text_anchor=anchor).text=words

    def line(x,y,u,v,color=rule,width=1):
        draw('line',x1=x,y1=y,x2=u,y2=v,stroke=color,stroke_width=width)

    draw('title').text='Moving one bend changes which prediction is steadier'
    draw('desc').text=('Two increasing roughness curves differ only in where the slope changes. '
                       'The larger training weight produces more drift with the first curve '
                       'and less with the second. All 164 continuous pairs are included.')
    draw('rect',width=1030,height=490,fill='#f8fbfa')
    text(30,41,'Moving one bend changes which prediction is steadier',27,bold=True)
    text(30,73,'Same 164 storm pairs, continuous frost and reference coverage. Only the roughness curve changes.',17,grey)
    text(30,119,'Response at full coverage',19,bold=True)
    text(510,119,'RMS drift in roughness, in millionths',19,bold=True)
    text(30,147,'Slope rises from 0.18 to 0.66',16,grey)
    text(510,147,'Smaller values mean less sensitivity to timing',16,grey)
    base = 365
    def fx(x):
        return round(81+354*x,3)
    def fy(y):
        return round(base-320*y,3)
    def bx(v):
        return round(653+.58*v,3)
    for i in range(4):
        y = fy(.2*i)
        text(65,y+5,f'{.2*i:.1f}',14,grey,'end')
        line(81,y,435,y)
    for i in range(5):
        x = fx(.25*i)
        line(x,base,x,base+5,grey)
        text(x,base+23,f'{.25*i:g}',14,grey,'middle')
    text(258,416,'Frost fraction',16,ink,'middle')
    line(81,173,81,base,grey)
    line(81,base,435,base,grey)
    for v in (0,250,500):
        line(bx(v),190,bx(v),base)
        text(bx(v),base+23,str(v),14,grey,'middle')
    for j,(t,a,b,x,y,d) in enumerate(pairs):
        color = colors[j]
        start = .09+a*t
        finish = start+b*(1-t)
        draw('polyline',points=f'81,{fy(.09)} {fx(t)},{fy(start)} 435,{fy(finish)}',
             fill='none',stroke=color,stroke_width=3,stroke_dasharray='8 4' if j else 'none')
        draw('circle',cx=fx(t),cy=fy(start),r=5,fill=color)
        label = f'Bend at {t:.3f}'
        text(fx(t)-8 if not j else fx(t)+7,fy(start)+(-21 if not j else 31),
             label,15,color,'end' if not j else 'start',True)
        top = 184+j*102
        text(510,top,label,16,color,bold=True)
        for row,(title,value) in enumerate((('Lower weight',x),('Higher weight',y))):
            h = top+14+row*27
            text(510,h+13,title,15)
            draw('rect',x=653,y=h,width=round(bx(value)-653,3),height=16,
                 fill=color if row else '#f8fbfa',stroke=color,stroke_width=2)
            text(bx(value)+10,h+13,f'{value:.2f}',15,ink,bold=True)
    text(510,416,'Weight refers to the training penalty on the interaction.',15,grey)
    line(30,436,1000,436)
    text(30,466,'Curves show full coverage for illustration. Drift uses the original masks. These examples do not measure visibility.',15,grey)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(diagram((HERE/'hinge.txt').read_text().splitlines()))
