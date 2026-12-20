"""Draw interval shares, preserving ties and mixed directions."""
from decimal import Decimal as D
from pathlib import Path
from xml.etree import ElementTree as ET
from audit import audit


def chart(report):
    audit(report)
    rows = [row.split() for row in report.splitlines()[2:]]
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='940',height='528',
                     viewBox='0 0 940 528',role='img')
    ET.SubElement(svg,'title').text = 'How much of the rounding range favours each fit?'
    ET.SubElement(svg,'desc').text = ('All three drifts rise together on 40.33 percent and fall on '
                                      '34.53 percent of the range. Omitting pair 30 changes those shares.')
    ET.SubElement(svg,'rect',width='940',height='528',fill='#fafaf7')
    ink = '#183347'
    def label(x,y,t,size=15,align='start',color=ink,weight='normal'):
        ET.SubElement(svg,'text',x=str(x),y=str(y),fill=color,**{
            'font-size':str(size),'text-anchor':align,'font-weight':weight,
            'font-family':'Arial, sans-serif'}).text = t

    colors = ('#ad481b','#d7dde2','#126c69')
    title = ('More drift','Tie or mixed','Less drift')
    label(27,36,'Does the higher penalty make the prediction steadier?',23,weight='bold')
    label(27,65,'Share of the common rounding range for each outcome. All input predictions stay fixed.')
    for group,heading in enumerate(('All 164 storm pairs','Omitting pair 30 from scoring')):
        top = 108+192*group
        label(27,top,heading,17,weight='bold')
        for i,t in enumerate(title):
            label(687+111*i,top,t,14,'end',ink if i==1 else colors[i],'bold')
        for j,name in enumerate(('Frost input','Roughness','Shading normal','All three together')):
            row = rows[4*group+j]
            assert row[:2]==[('all','omit30')[group],('input','rough','normal','joint')[j]]
            y = top+35+34*j
            weight = 'bold' if j==3 else 'normal'
            label(27,y,name,15,weight=weight)
            x = D(188)
            for i,value in enumerate(row[6:9]):
                width = D(value)*400/10**6
                if width:
                    ET.SubElement(svg,'rect',x=str(x),y=str(y-15),width=str(width),
                                  height='19',fill=colors[i])
                label(687+111*i,y,f'{D(value)/10000:.2f}%',15,'end',ink,weight)
                x += width
            assert x==588
    label(27,483,'Each bar totals 100%. The middle category includes mixed directions only in the joint rows.',14)
    label(27,507,'The percentages describe sensitivity to a numerical convention. They do not count storms.',14)
    ET.indent(svg)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(chart(Path(__file__).with_name('results.txt').read_text(encoding='ascii')))
