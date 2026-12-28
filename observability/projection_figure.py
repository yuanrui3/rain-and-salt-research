"""Illustrate the known-camera and three-anchor comparisons at one noise bound."""
from pathlib import Path
from fractions import Fraction as F
from xml.etree import ElementTree as ET
from contact_projection import project,check,DEPTH

HERE = Path(__file__).resolve().parent


def values():
    lines = (HERE/'contact-projection.txt').read_text().splitlines()[1:]
    assert len(lines)==36
    rows = [line.split() for line in lines if line.split()[1]=='3/5' and line.split()[3]=='1/16']
    assert len(rows)==3
    text = (HERE/'ContactProjection.md').read_text()
    for d,fields in zip((500,1500,5000),rows):
        e = F(1,16)
        anchors,t = project(DEPTH,F(3,5),F(4,5),d)
        known,adjust,maximum = check(anchors,t,e)
        assert fields[0]==str(d) and fields[2]=='%.9f'%t and fields[4]=='%.9f'%maximum
        assert (t>2*e)==(not known) and (t>maximum+2*e)==(not adjust)
        assert (known,adjust)=={500:(False,False),1500:(False,True),5000:(True,True)}[d]
        row = '| %g m | %.6f px | %.6f px | %.6f px |'%(d/1000,t,2*e,maximum+2*e)
        assert row in text
        yield d/1000,float(t),float(2*e),float(maximum+2*e)


def draw():
    ink,blue,amber,muted = '#183147','#185f98','#9b4e13','#445e71'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="535" viewBox="0 0 1080 535" role="img" aria-labelledby="name description">',
           '<title id="name">Which shifts rule out a flat surface?</title>',
           '<desc id="description">At half a metre both comparisons rule out the flat alternative. At one and a half metres, only the known projection does. At five metres neither does.</desc>',
           '<rect width="1080" height="535" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,s,size=17,color=ink,weight=400,anchor='start'):
        out.append(f'<text x="{x:.2f}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{s}</text>')
    def line(x,y,u,v,color,width=1):
        out.append(f'<line x1="{x:.2f}" y1="{y}" x2="{u:.2f}" y2="{v}" stroke="{color}" stroke-width="{width}"/>')
    label(38,46,'Can registration explain the shift?',32,weight=700)
    label(38,80,'Synthetic lowering of 209.903 µm   ·   Tracking error up to 1/16 pixel per reading   ·   Oblique view',18,muted)
    def axis(x):
        return 155+1600*x
    def marker(x,y,kind):
        if kind==0:
            out.append(f'<circle cx="{x:.2f}" cy="{y}" r="8" fill="{ink}"/>')
        else:
            line(x,y-15,x,y+15,blue if kind==1 else amber,5)
            if kind==2:
                line(x-6,y-15,x+6,y-15,amber,4)
    for i,(pos,caption,color) in enumerate([(46,'Projected shift',ink),(309,'Known camera limit',blue),(665,'Three-anchor limit',amber)]):
        marker(pos,124,i)
        label(pos+20,130,caption,18,color,700)
    for i in range(6):
        x = axis(i/10)
        line(x,162,x,408,'#d5e2ea')
        label(x,438,'%.1f'%(i/10),16,muted,anchor='middle')
    for j,(d,t,k,a) in enumerate(values()):
        y = 195+88*j
        label(116,y+6,'%g m'%d,20,weight=700,anchor='end')
        line(axis(0),y,axis(.5),y,'#c5d4df',2)
        for index,v in enumerate((t,k,a)):
            marker(axis(v),y,index)
        label(axis(t),y-17,'%.3f'%t,17,ink,700,'middle')
    label(555,472,'Horizontal position change in pixels',18,ink,700,'middle')
    label(38,512,'A dot to the right of a limit rules out that flat alternative. Distance is measured along the viewing direction.',16,muted)
    out.extend(['</g>','</svg>'])
    return '\n'.join(out)


if __name__=='__main__':
    svg = draw()
    assert sum(e.tag.endswith('circle') for e in ET.fromstring(svg).iter())==4
    print(svg)
