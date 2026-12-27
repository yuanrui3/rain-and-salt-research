"""Absolute error ranges across the 64 comparisons in micrometres."""
from pathlib import Path
from decimal import Decimal as D


def render():
    data=(Path(__file__).parent/'midpoint.txt').read_text().splitlines()
    coarse=D(data[0].split()[-1])*1000
    rows=[row.split() for row in data[3:67]]
    assert [(int(r[0]),int(r[1])) for r in rows]==[(s,k) for s in range(18024,18040) for k in range(4)]
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 434" role="img" aria-labelledby="title desc">',
         '<title id="title">The fitted midpoints still miss the reference</title>',
         '<desc id="desc">Mean absolute thickness contrast error in micrometres across 64 fits per weight. Every midpoint error exceeds the coarse error.</desc>',
         '<rect width="960" height="434" fill="#fafaf7"/>',
         '<g font-family="sans-serif" fill="#182e39">']
    def text(x,y,v,size=16,align="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}">{v}</text>')
    def pos(v):
        assert 0<=v<=2
        return D(238)+v*338
    text(32,40,'Even perfect agreement at the midpoint leaves a gap',26)
    text(32,72,'Mean absolute error in the ice thickness contrast (µm)   ·   Range over 16 draws × 4 partitions',17)
    for j in range(5):
        x=pos(D(j)/2)
        out.append(f'<path d="M{x} 123 V354" stroke="#d9dfde"/>')
        text(x,380,f'{j/2:.1f}',15,'middle')
    x=pos(coarse)
    text(x,110,f'Coarse solver  {coarse:.3f}',16,'middle')
    out.append(f'<path id="coarse" d="M{x} 121 V354" stroke="#994218" stroke-width="2" stroke-dasharray="6 4"/>')
    for i,col in enumerate([11,7,12,8]):
        y=145+i*53+(i//2)*22
        values=[D(r[col])*1000 for r in rows]
        low,high=min(values),max(values)
        assert coarse<low<high
        a,b=pos(low),pos(high)
        color=['#365778','#007664'][i%2]
        label=['Lower','Higher'][i//2]+[' weight',' midpoint'][i%2]
        text(32,y+6,label,17)
        out.append(f'<path id="range{i}" d="M{a} {y} H{b}" stroke="{color}" stroke-width="8"/>')
        text(a-12,y+6,f'{low:.3f}',16,'end')
        text(b+12,y+6,f'{high:.3f}',16)
    text(32,414,'Midpoint rows replace each pair’s two scheduled contrasts by their mean. The original draw is excluded.',15)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    print(render())
