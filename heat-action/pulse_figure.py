"""Render deterministic error curves for the synthetic pulse clock."""
from xml.etree import ElementTree as ET
from pulse_period import error
from pulse_clock import design


def draw():
    ink,blue,muted,green = '#152c42','#245ba6','#496277','#11654d'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 660" width="1080" height="660" role="img" aria-labelledby="name info">',
           '<title id="name">When finer clocks lose accuracy</title>',
           '<desc id="info">With 88 save messages a clock with 175 bins first averages at most one wrong timestamp. The next 590 bin counts include 467 failures. The last failure is at 764. The lower chart magnifies the final crossings.</desc>',
           '<rect width="1080" height="660" fill="white"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def text(x,y,s,size=17,anchor='start',color=ink,weight=400):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{s}</text>')
    def line(x1,y1,x2,y2,color='#dbe2e8',width=1):
        out.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{width}"/>')
    text(36,40,'A finer clock can move the mean back above one mistake',29,weight=700)
    text(36,72,'Expected wrong timestamps out of 541  ·  88 save messages  ·  Best code for each bin count',19,color=muted)
    def plot(lo,hi,y0,y1,top,bottom,yticks,xticks,places,marks):
        def x(b):
            return 110+920*(b-lo)/(hi-lo)
        def y(v):
            return bottom-(bottom-top)*(float(v)-y0)/(y1-y0)
        out.append(f'<rect x="110" y="{y(1):.2f}" width="920" height="{bottom-y(1):.2f}" fill="#dcf3ea"/>')
        for v in yticks:
            line(110,y(v),1030,y(v),green if v==1 else '#dbe2e8',1.6 if v==1 else 1)
            text(94,y(v)+6,f'{v:.{places}f}',16,'end',green if v==1 else muted)
        for b in xticks:
            line(x(b),bottom,x(b),bottom+6,muted)
            text(x(b),bottom+25,str(b),16,'middle',muted)
        points = []
        for b in range(lo,hi+1):
            v = error(b,88)
            assert v==design(b,88)[1] and y0<=v<=y1
            points.append(f'{x(b):.2f},{y(v):.2f}')
        out.append('<polyline fill="none" stroke="'+blue+'" stroke-width="2.6" stroke-linejoin="round" points="'+' '.join(points)+'"/>')
        for b,tx,ty,caption in marks:
            xx,yy = x(b),y(error(b,88))
            line(xx,yy,tx-6,ty-6,blue,1.3)
            out.append(f'<circle cx="{xx:.2f}" cy="{yy:.2f}" r="4.2" fill="{blue}"/>')
            text(tx,ty,caption,17,color=blue,weight=700)
    plot(175,825,.995,1.043,108,305,[1,1.01,1.02,1.03,1.04],
         [175,256,352,440,528,616,704,765,825],2,
         [(211,224,121,'211 bins · 1.039 mistakes'),(175,136,247,'First pass')])
    text(36,379,'The last crossings',23,weight=700)
    text(1030,378,'Shaded area meets the goal of at most one mistake',17,'end',green)
    plot(690,825,.997,1.001,411,565,[.997,.998,.999,1,1.001],
         [690,704,730,750,765,790,810,825],3,
         [(764,667,427,'Last failure at 764 bins')])
    text(570,623,'Number of equal time bins',19,'middle',ink,700)
    text(570,648,'Each point represents an integer count. The lines connect adjacent counts.',15,'middle',muted)
    out.extend(['</g>','</svg>'])
    return '\n'.join(out)


if __name__=='__main__':
    svg = draw()
    root = ET.fromstring(svg)
    assert [len(c.attrib['points'].split()) for c in root.iter() if c.tag.endswith('polyline')]==[651,136]
    assert sum(error(b,88)>1 for b in range(176,766))==467
    assert error(764,88)>1>=error(765,88)
    print(svg)
