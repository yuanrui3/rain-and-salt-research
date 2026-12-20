"""Draw access at tick three and the moisture clock at one downstream site."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET

from gate import SCHEDULES, SITES, geometry, ledger, traverse


def diagram():
    row = next(s for s in Path(__file__).with_name('gate.txt').read_text().splitlines()
               if s.startswith('matched ')).split()
    events = tuple(map(int,row[-2].split(',')))
    target = tuple(map(int,row[-1].split(',')))
    stages,_ = ledger(events)
    assert stages==[3,0,2,0,0,0] and target==(2,0)
    graphs,_,_ = geometry()
    svg = ET.Element('svg',width='1030',height='550',viewBox='0 0 1030 550',
                     role='img',xmlns='http://www.w3.org/2000/svg')
    ink,wet,wall,muted = '#18384b','#006d71','#a53b1c','#496270'
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def text(x,y,msg,size=16,colour=ink,bold=False,anchor='start'):
        draw('text',x=x,y=y,font_size=size,fill=colour,text_anchor=anchor,
             font_family='Arial, sans-serif',font_weight='bold' if bold else 'normal').text=msg
    draw('title').text='A passage that opens after the water has gone'
    draw('desc').text=('At tick three only the open passage lets the water reach the marked site. '
                       'Three ticks later moisture there is 1/8 versus 1/32.')
    draw('rect',width=1030,height=550,fill='#f7faf9')
    text(28,39,'An open passage cannot wet the bank retroactively',26,bold=True)
    text(28,68,'Both branches end with the passage open and the water at zero. The marked site last got wet at different times.',16,muted)
    text(28,111,'Access at tick 3',16,muted,True)
    text(278,111,'Tick',16,muted,True)
    for i,z in enumerate(stages):
        x = 448+98*i
        text(x,111,str(i+1),16,muted,True,'middle')
        text(x,141,str(z),18,ink,True,'middle')
    text(278,141,'Water level',16)
    draw('rect',x=603,y=154,width=82,height=325,rx=7,fill='#f5e7db')
    values = []
    for k,name in enumerate(('open','opening')):
        y = 179+168*k
        schedule = SCHEDULES[name]
        graph = graphs[schedule[2]]
        reach = traverse(graph,stages[2])
        def loc(p):
            return 41+54*p[0],y+36*p[1]
        for p in SITES:
            px,py = loc(p)
            for q in graph[p]:
                if q>p:
                    qx,qy = loc(q)
                    draw('line',x1=px,x2=qx,y1=py,y2=qy,stroke='#a4bec6',stroke_width=2)
        gaps = [(-12,24),(48,120)] if schedule[2] else [(-12,120)]
        for a,b in gaps:
            draw('line',x1=122,x2=122,y1=y+a,y2=y+b,stroke=wall,stroke_width=5)
        for p in SITES:
            px,py = loc(p)
            draw('circle',cx=px,cy=py,r=9,stroke=wet,stroke_width=2,fill=wet if p in reach else 'white')
            if p==target:
                draw('circle',cx=px,cy=py,r=14,stroke=ink,stroke_width=2,fill='none')
        text(41,y+41,'S',13,'white',True,'middle')
        text(278,y+11,'Always open' if k==0 else 'Opens at tick 4',19,ink,True)
        text(278,y+54,'Reached?',16,muted)
        text(278,y+99,'Moisture',16,muted)
        m = F(0)
        for i,z in enumerate(stages):
            x = 448+98*i
            reached = target in traverse(graphs[schedule[i]],z)
            m = F(1) if reached else m/2
            text(x,y+54,'Yes' if reached else 'No',16,wet if reached else muted,reached,'middle')
            draw('rect',x=x-37,y=y+69,width=74,height=42,rx=5,fill=wet if reached else '#dce8ea')
            text(x,y+97,str(m),18,'white' if reached else ink,True,'middle')
        values.append(m)
    assert values==[F(1,8),F(1,32)] and values[0]-values[1]==F(row[6])
    text(28,507,'S marks the source. Filled sites are reachable. The double circle marks site (2, 0). The brown line shows the barrier.',15,muted)
    text(28,532,'The level falls to zero at tick 4. With no further wetting, both moisture values halve each tick.',15,muted)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(diagram())
