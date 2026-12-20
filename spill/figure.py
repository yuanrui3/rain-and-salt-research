"""Render the order of overflow and the identical downstream request."""
from xml.etree import ElementTree as ET

from storage import sequence, transfer
from test_transfer import explicit


def diagram():
    svg = ET.Element('svg',width='1020',height='422',viewBox='0 0 1020 422',
                     role='img',xmlns='http://www.w3.org/2000/svg')
    ink,blue,brown,grey = '#14354b','#006e75','#9d441d','#496270'
    def draw(tag,**attrs):
        return ET.SubElement(svg,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    def label(x,y,msg,size=16,anchor='start',colour=ink,bold=False):
        draw('text',x=x,y=y,text_anchor=anchor,font_size=size,font_family='Arial, sans-serif',
             font_weight='bold' if bold else 'normal',fill=colour).text=msg
    draw('title').text='When the spill arrives matters to the receiving pond'
    draw('desc').text=('Ten units spill at event two or four. A request for ten units just '
                       'after event two leaves the receiving pond empty or full at the end.')
    draw('rect',width=1020,height=422,fill='#f7faf9')
    label(28,40,'The same overflow can leave a second pond empty or full',25,bold=True)
    label(28,68,'Both ponds start empty and hold 10 units each. Water moves immediately from the first to the second.',16,colour=grey)
    xs = [228,330,555,657,759]
    for i,x in enumerate(xs,1):
        label(x,111,f'Event {i}',15,'middle',grey,True)
    draw('rect',x=387,y=89,width=112,height=272,fill='#f4e6d9',rx=8)
    label(443,111,'Withdraw',15,'middle',brown,True)
    label(909,111,'Final volume',15,'middle',grey,True)
    histories = [(10,10,-10,10,-10),(10,-10,10,10,-10)]
    assert sequence(10,histories[0])==sequence(10,histories[1])
    for i,row in enumerate(histories):
        y = 154+i*123
        label(28,y,'First pond',16,bold=True)
        label(28,y+47,'Second pond',16,bold=True)
        water = 0
        for j,(x,event) in enumerate(zip(xs,row),1):
            label(x,y,f'{event:+d}'.replace('-', '−'),17,'middle',ink)
            _,amount,*_ = explicit(10,10,0,0,row[:j],{2:-10} if j>2 else {})
            draw('rect',x=x-33,y=y+20,width=66,height=38,fill=blue if amount else '#dce7ea',rx=4)
            label(x,y+46,str(amount),19,'middle','white' if amount else ink,True)
            if j==2:
                label(443,y,'Ask for 10',15,'middle',brown)
                label(443,y+46,f'Get {amount}',17,'middle',brown,True)
            water = amount
        up,down,sent,_,_,_ = transfer(10,10,0,0,row,{2:-10})
        assert sent==10 and down==water
        label(909,y,str(up),17,'middle',grey)
        label(909,y+48,str(down),28,'middle',blue,True)
    draw('line',x1=24,x2=996,y1=233,y2=233,stroke='#c2d6d9',stroke_width=1)
    label(28,396,'Signed values are inputs to the first pond. Boxes show the second pond after each transfer, before any withdrawal.',15,colour=grey)
    return ET.tostring(svg,encoding='unicode')


if __name__ == '__main__':
    print(diagram())
