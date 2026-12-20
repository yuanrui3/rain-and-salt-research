"""Draw the full-aperture error enclosures directly from the verified rows."""
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET


def figure(text):
    rows = {}
    caps = ('0','1/10','1/4','1/2','3/4','1')
    for line in text.splitlines()[20:]:
        g,e,name,a,b,*_ = line.split()
        if g=='41/20':
            assert (e,name) not in rows and 0<=F(a)<=F(b)<=8
            rows[e,name] = F(a),F(b)
    assert len(rows)==18
    svg = ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='920',height='440',
                     viewBox='0 0 920 440',role='img')
    ET.SubElement(svg,'title').text = 'Detector asymmetry and the minimum error for each snow sample'
    ET.SubElement(svg,'desc').text = ('Each bar brackets a minimum relative error for a pair of readings. '
                                      'The dashed line marks five percent. These are numerical bounds.')
    ET.SubElement(svg,'rect',width='920',height='440',fill='#fcfcf9')
    def label(x,y,text,size=14,align='start',color='#213b49',weight='normal'):
        ET.SubElement(svg,'text',x=str(x),y=str(y),fill=color,**{
            'font-size':str(size),'text-anchor':align,'font-weight':weight,
            'font-family':'Arial, sans-serif'}).text = text

    label(30,37,'Minimum error for the two snow readings',24,weight='bold')
    label(30,63,'2.05° half-angle  ·  700 nm  ·  Bars show numerical bounds for each specimen')
    label(30,101,'Asymmetry',13,weight='bold')
    label(30,117,'limit',13,weight='bold')
    def pos(value):
        n = round(1000*(146+91*value))
        return f'{n//1000}.{n%1000:03d}'
    for tick in range(9):
        x = pos(tick)
        color = '#944718' if tick==5 else '#48616b'
        label(x,107,str(tick)+'%',14,'middle',color,'bold' if tick==5 else 'normal')
        ET.SubElement(svg,'line',x1=x,x2=x,y1='120',y2='391',
                      stroke=color if tick==5 else '#dce3e3',
                      **{'stroke-dasharray':'5 3' if tick==5 else 'none'})
    colors = ('#13568b','#a53a62','#126954')
    for i,name in enumerate(('S1','S2','S3')):
        label(717+60*i,61,name,16,color=colors[i],weight='bold')
        for j,cap in enumerate(caps):
            y = 140+46*j+(i-1)*10
            if i==1:
                label(30,y+5,cap,15)
            a,b = rows[cap,name]
            bar = ET.SubElement(svg,'line',x1=pos(a),x2=pos(b),y1=str(y),y2=str(y),
                                stroke=colors[i],**{'stroke-width':'5','stroke-linecap':'round'})
            ET.SubElement(bar,'title').text = f'{name} at {cap}, {float(a):.6f}% to {float(b):.6f}%'
    label(30,421,'0 requires equal weights at opposite offsets. 1 permits any weights. The dashed line marks 5%.')
    ET.indent(svg)
    return ET.tostring(svg,encoding='unicode')


if __name__=='__main__':
    print(figure(Path(__file__).with_name('results.txt').read_text(encoding='ascii')))
