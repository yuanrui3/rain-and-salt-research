"""Display every predeclared joint count, including zeroes."""
from pathlib import Path
from xml.etree import ElementTree as ET
from window_report import report


def figure(text):
    rows = [row.split('|')[1:-1] for row in report(text).splitlines()[2:14]]
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='1000',height='448',
                     viewBox='0 0 1000 448',role='img')
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    ink,subtle,teal,rust = '#153548','#425d6c','#006b68','#994419'
    def label(x,y,value,size=15,anchor='start',color=ink,bold=False):
        node = draw('text',x=x,y=y,font_size=size,text_anchor=anchor,fill=color,
                    font_family='Arial, sans-serif',font_weight='bold' if bold else 'normal')
        node.text = value
    draw('title').text = 'Effect of increasing exposure from 90 to 120 seconds'
    draw('desc').text = ('Each panel contains the same twelve synthetic pairs. Rows classify the '
                         'change in error at closing time. Columns classify the change against '
                         'the corresponding exposure average. Cells show pair counts.')
    draw('rect',width=1000,height=448,fill='#f9faf8')
    label(28,38,'Which exposure gave the smaller error?',25,bold=True)
    label(28,66,'Each panel counts the same 12 weather pairs. Lower means the 120 s window beat the 90 s window.',16,color=subtle)
    for j,name in enumerate(('Analytic material','Neural material')):
        x = 326+436*j
        label(x,111,name,19,'middle',bold=True)
        draw('line',x1=x-196,x2=x+196,y1=123,y2=123,stroke='#9eb0ba')
    names = ('Lower','Tied','Higher')
    label(27,193,'At close',15,bold=True)
    label(545,167,'Error over the matching exposure',15,'middle',subtle)
    for i,name in enumerate(names):
        label(98,234+54*i,name,15,'end',subtle)
    for j in range(4):
        left = 128+214*j+8*(j//2)
        label(left+91,147,('Interaction','Pooled images')[j%2],16,'middle',bold=True)
        for i,name in enumerate(names):
            label(left+30+61*i,193,name,14,'middle',subtle)
        for r in range(3):
            m,metric,row,*values = [s.strip() for s in rows[3*j+r]]
            assert m==('Analytic','Neural')[j//2] and metric==('interaction','pooled')[j%2]
            assert row==('lower','tie','higher')[r] and len(values)==3
            for c,value in enumerate(values):
                shade = {(0,2):teal,(2,0):rust}.get((r,c))
                x,y = left+61*c,202+54*r
                draw('rect',x=x,y=y,width=58,height=51,rx=4,fill=shade or '#e4ecee')
                label(x+29,y+33,value,20,'middle','white' if shade else ink,True)
    for x,color,note in ((28,teal,'Lower at close, higher over the exposure'),
                         (501,rust,'Higher at close, lower over the exposure')):
        draw('rect',x=x,y=382,width=17,height=17,rx=2,fill=color)
        label(x+26,396,note,15)
    label(28,428,'Interaction measures how update timing changes the weather-order effect. Pooled error uses all four images.',15,color=subtle)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(figure(Path(__file__).with_name('window.txt').read_text()))
