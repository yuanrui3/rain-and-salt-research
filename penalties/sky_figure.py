"""Draw the disagreement intervals from the verified four-direction report."""
from pathlib import Path
from fractions import Fraction as F


def intervals(text):
    rows = [line.split() for line in text.splitlines() if line.startswith('continuous transfer ')]
    assert [r[2] for r in rows]==list('EWNS')
    data = []
    for _,_,tag,both,apart,right,left,length in rows:
        a,b = F(left),F(right)
        assert both==apart=='HLL' and 0<a<F(1,20)<b<F(14,100)
        assert abs(b-a-F(length))<=F(15,10**11)
        data.append((tag,a,b))
    return data


def render(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 450" role="img" aria-labelledby="title desc">',
           '<title id="title">When two lighting scores disagree</title>',
           '<desc id="desc">All four intervals include five percent tilted intensity. The separate score switches first in each direction.</desc>',
           '<rect width="960" height="450" fill="#f8f8f4"/>',
           '<g fill="#18313b" font-family="Arial, sans-serif">']

    def label(x,y,text,size=16,anchor='start',weight=400,color='#18313b'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{color}">{text}</text>')

    label(30,36,'When two lighting scores disagree',26,weight=700)
    label(30,65,'Continuous frost with 0.483% of the storm weight transferred within one fold',18)
    label(30,98,'Tilted lamp',15,weight=700)
    label(165,98,'Share of total light from the tilted lamp',15,weight=700)
    for n in range(0,15,2):
        x = 165+50*n
        svg.append(f'<path d="M{x} 127V340" stroke="#ccd6d5"/>')
        label(x,120,f'{n}%',15,'middle')
    for i,(tag,a,b) in enumerate(data):
        y = 158+52*i
        l,r = (float(165+5000*v) for v in (a,b))
        label(30,y+6,dict(E='East',W='West',N='North',S='South')[tag],18)
        svg.append(f'<path d="M{l:.6f} {y}H{r:.6f}" stroke="#176d70" stroke-width="10"/>')
        for x,value,anchor,dx in ((l,a,'end',-12),(r,b,'start',12)):
            svg.append(f'<circle cx="{x:.6f}" cy="{y}" r="6" fill="#f8f8f4" stroke="#176d70" stroke-width="3"/>')
            label(f'{x+dx:.3f}',y+6,f'{float(value*100):.2f}%',16,anchor,700)
    svg.append('<path d="M415 127V340" stroke="#a63717" stroke-width="3" stroke-dasharray="6 4"/>')
    label(415,361,'5% tilted light',16,'middle',700,'#a63717')
    label(30,398,'Between the circles, drift rises under simultaneous light and falls when separate scores are averaged.',17)
    label(30,426,'At 5%, the same disagreement holds at every azimuth. The chart shows the first 14% of the range.',16)
    return '\n'.join(svg+['</g>','</svg>',''])


if __name__=='__main__':
    print(render(intervals(Path(__file__).with_name('TransferSky.md').read_text())),end='')
