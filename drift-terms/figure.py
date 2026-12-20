"""Waterfall of the pre-mask change, directly from the audited table."""
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET

from audit import audit


def build(text):
    audit(text)
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='940',height='430',
                     viewBox='0 0 940 430',role='img')
    ET.SubElement(svg,'title').text = 'How the change in mean squared frost drift adds up'
    ET.SubElement(svg,'desc').text = ('The first two terms sum to a decrease on all pairs. '
        'Weaker cancellation changes that to an increase. Without pair 30 the total decreases.')
    ET.SubElement(svg,'rect',width='940',height='430',fill='#fafaf8')
    ink = '#182e43'
    def label(x,y,words,size=14,align='start',color=ink,weight='normal'):
        ET.SubElement(svg,'text',x=str(x),y=str(y),fill=color,**{
            'font-size':str(size),'text-anchor':align,'font-weight':weight,
            'font-family':'Arial, sans-serif'}).text = words

    def line(x,y,u,v,color):
        ET.SubElement(svg,'line',x1=str(x),y1=str(y),x2=str(u),y2=str(v),stroke=color)

    label(28,36,'Why continuous frost drift increased',24,weight='bold')
    label(28,62,'Change in mean squared drift before coverage, in units of 10⁻⁹. Higher penalty minus lower penalty.')
    for y,name in zip((154,214,274,334),('Contrast term','Shared shift','Cross term','Total change')):
        label(28,y,name,16,weight='bold' if y==334 else 'normal')
    for j,(group,title) in enumerate((('all','All 164 pairs'),('omit30','Omitting pair 30'))):
        start = 180+380*j
        zero = start+210
        label(start+166,103,title,17,'middle',weight='bold')
        for tick in (-30,-20,-10,0,10):
            x = zero+tick*7
            line(x,118,x,354,'#76818b' if tick==0 else '#dce2e7')
            label(x,374,str(tick).replace('-','−'),13,'middle')
        entry, = [row.split()[4:] for row in text.splitlines()
                  if row.startswith('open segment '+group+' difference ')]
        cursor = zero
        for i,n in enumerate(entry):
            value = D(n)*10**9
            y = 148+60*i
            if i==3:
                cursor = zero
            end = cursor+round(value*7)
            color = '#1b6964' if value<0 else '#b34b23'
            ET.SubElement(svg,'rect',x=str(min(cursor,end)),y=str(y-13),
                          width=str(abs(cursor-end)),height='26',rx='2',fill=color)
            if i<2:
                line(end,y+13,end,y+47,'#82919c')
            label(end+(6 if value>0 else -6),y+5,f'{value:+.2f}'.replace('-','−'),
                  14,'start' if value>0 else 'end',color,'bold')
            cursor = end
    label(28,411,'Bars accumulate from top to bottom. The last bar starts again at zero. Each panel uses the same scale.')
    ET.indent(svg)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(build(Path(__file__).with_name('results.txt').read_text(encoding='ascii')))
