"""Show every reported point and the ten-pass subset on separate plot scales."""
import math
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from measure import read


def chart():
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="980" height="580" viewBox="0 0 980 580" role="img" aria-labelledby="title desc">',
             '<title id="title">Surface volume relative to each plot before traffic</title>',
             '<desc id="desc">Each panel uses its own vertical scale. Solid dots mark ten-pass observations and open circles mark the extra observations. HSM pass 35 is missing.</desc>',
             '<rect width="980" height="580" rx="12" fill="#f6f8fa"/>',
             '<g font-family="Arial, sans-serif" fill="#1c3341">']
    def text(x,y,s,size=15,attributes=''):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" {attributes}>{s}</text>')
    def point(x,y,kept):
        fill,stroke = ('#006959','#006959') if kept else ('#f6f8fa','#ac4e13')
        parts.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{fill}" stroke="{stroke}" stroke-width="2.5"/>')
    text(26,35,'Surface volume relative to each plot before traffic',24,'font-weight="bold"')
    text(26,64,'Change in litres · separate vertical scales',16)
    point(493,58,True)
    text(509,64,'Every tenth pass and baseline')
    point(757,58,False)
    text(773,64,'Extra observation')
    for j,(name,series) in enumerate(read()):
        values = {p:int(1000*(F(v)-F(series[0]))) for p,v in series.items()}
        lower = 10*math.floor(min(values.values())/10)
        upper = 10*math.ceil(max(values.values())/10)
        assert upper>lower
        def position(p,v):
            return (160+19*p,104+135*j+round(94*(upper-v)/(upper-lower)))
        text(26,156+135*j,name,18,'font-weight="bold"')
        for value in sorted({lower,upper}):
            y = position(0,value)[1]
            text(140,y+5,value,15,'text-anchor="end"')
            parts.append(f'<path d="M160 {y}H920" stroke="#c7d2d8"/>')
        for p in range(0,41,10):
            x,y = position(p,upper)
            parts.append(f'<path d="M{x} {y}v94" stroke="#c7d2d8"/>')
            if j==2:
                text(x,y+121,p,15,'text-anchor="middle"')
        for p,v in values.items():
            point(*position(p,v),p%10==0)
        if name=='LKT':
            # Mark the largest rise, using only the two observed endpoints.
            a,b = max(((p,q) for p in values for q in values if p<q),
                      key=lambda pq:values[pq[1]]-values[pq[0]])
            x1,y1 = position(a,values[a])
            x2,y2 = position(b,values[b])
            top = min(y1,y2)-25
            parts.append(f'<path d="M{x1} {y1-11}V{top}H{x2}V{y2-11}" stroke="#704019" fill="none"/>')
            text((x1+x2)//2,top-7,f'{values[b]-values[a]} L rise',14,
                 'fill="#704019" text-anchor="middle" font-weight="bold"')
        if name=='HSM':
            text(825,94,'35 missing',13,'text-anchor="middle"')
    text(540,522,'Number of passes',17,'text-anchor="middle"')
    text(26,560,'Adapted from Ferenčík et al. (2022), Table 9, doi:10.3390/f13070976 · CC BY 4.0 · Baseline subtracted, units converted.',14)
    parts.extend(['</g>','</svg>'])
    svg = '\n'.join(parts)
    assert len(ET.fromstring(svg).findall('.//{*}circle'))==31
    return svg


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(chart())
