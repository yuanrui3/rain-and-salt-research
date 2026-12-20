"""Draw the centred step and the maximizing pattern inside two probe footprints."""
from math import radians,sqrt
from xml.etree import ElementTree as ET
from angular import rows
from cone import ellipse


def figure():
    _,_,angle = list(rows())[-1]
    center,a,b,_ = ellipse(10,radians(50),radians(12.5))
    scale = 30
    c,a,b = center*scale,a*scale,b*scale
    height = b*sqrt(1-(c/a)**2)
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='940',height='420',
                     viewBox='0 0 940 420',role='img')
    def element(tag,**kw):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in kw.items()})
    ink,one,zero,muted = '#16364a','#83d1be','#ffffff','#465f71'
    def label(x,y,s,size=15,bold=False,colour=ink):
        element('text',x=x,y=y,font_size=size,text_anchor='middle',fill=colour,
                font_weight='bold' if bold else 'normal',font_family='Arial, sans-serif').text=s
    element('title').text = 'Two static fields under the same opposite views'
    element('desc').text = ('With angular weights each view gives half to either half-plane. '
                            'Select the left overlap and right exclusive patch to maximize contrast.')
    element('rect',width=940,height=420,fill='#f6f8f8')
    label(470,35,'Two probes aimed at one point',24,True)
    label(470,62,'Tilt 50°   ·   Half-angle 12.5°   ·   Uniform sensitivity per solid angle',16,colour=muted)
    for j,x in enumerate((237,703)):
        y = 218
        label(x,106,('Centred step','Largest possible difference')[j],19,True)
        # The right half of the shared lens is the right cap of the left ellipse.
        element('ellipse',cx=x-c,cy=y,rx=a,ry=b,fill=zero)
        element('ellipse',cx=x+c,cy=y,rx=a,ry=b,fill=one)
        if j:
            element('path',d=f'M{x},{y-height} A{a},{b} 0 0 1 {x},{y+height} Z',fill=zero)
        else:
            element('rect',x=x-a-c,y=y-b,width=a+c,height=2*b,fill='#f6f8f8')
            element('path',d=f'M{x},{y-height} A{a},{b} 0 1 0 {x},{y+height} Z',fill=zero)
        for offset,dash in ((c,'none'),(-c,'5 3')):
            element('ellipse',cx=x+offset,cy=y,rx=a,ry=b,fill='none',stroke=ink,
                    stroke_width=2,stroke_dasharray=dash)
        element('line',x1=x,y1=y-86,x2=x,y2=y+86,stroke=ink,stroke_dasharray='2 3')
        element('circle',cx=x,cy=y,r=4,fill=ink)
        label(x,335,'Reading difference   '+('0.00%' if j==0 else f'{angle:.2%}'),18,True)
    label(470,374,'Green = 1 within the footprints. White = 0. The dot marks the common aim point.',15)
    label(470,399,'Solid outline = view P. Dashed outline = view Q. Each panel shows both footprints.',14,colour=muted)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(figure())
