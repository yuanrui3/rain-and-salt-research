"""Plot the minimum accepted grid values. All quantities are derived decisions."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def figure():
    fields = (HERE/'directions.txt').read_text().splitlines()[1].split()
    assert fields[0]=='floor'
    ab,ac,bc,joint = map(int,fields[1:5])
    assert max(ab,ac,bc)+1<joint
    rows = [('550 and 750 nm',bc),('450 and 550 nm',ab),('450 and 750 nm',ac),
            ('All three bands',joint)]
    ink, muted, teal, rust = '#16394a','#465c68','#026a61','#a64221'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 430" width="1040" height="430" role="img" aria-labelledby="title desc">',
           '<title id="title">Three projections pass before a common blend fits</title>',
           '<desc id="desc">All three pairwise lines fit by grid index 304. A joint fit needs at least 348 on the same grid.</desc>',
           '<rect width="1040" height="430" fill="#f7f9f8"/>',
           '<g font-family="Helvetica, Arial, sans-serif">']
    def x(k):
        return 240+5*(k-220)
    def text(px,y,label,size=16,color=ink,align='start',weight='normal'):
        out.append(f'<text x="{px}" y="{y}" fill="{color}" font-size="{size}" text-anchor="{align}" font-weight="{weight}">{label}</text>')
    text(28,43,'Each band pair fits before all three can agree',28,weight='bold')
    text(28,73,'One laboratory record (mars_hot_5)  /  58 visits  /  Minimum accepted floor on the tested grid',17,muted)
    start,stop=x(max(ab,ac,bc)+1),x(joint+1)
    out.append(f'<rect x="{start}" y="120" width="{stop-start}" height="205" fill="#f7e6ca"/>')
    text((start+stop)//2,109,'Only the pairwise fits pass',15,rust,'middle','bold')
    for k in range(220,361,20):
        out.append(f'<path d="M{x(k)} 120v205" stroke="#cad5d4"/>')
        text(x(k),348,k,15,muted,'middle')
    for i,(name,low) in enumerate(rows):
        y,k = 145+51*i,low+1
        colour = teal if i!=3 else rust
        text(28,y+6,name,18,colour,weight='bold')
        out.append(f'<path d="M240 {y}H940" stroke="#d8e0df" stroke-width="5"/>')
        out.append(f'<path d="M{x(k)} {y}H940" stroke="{colour}" stroke-width="8"/>')
        out.append(f'<circle cx="{x(k)}" cy="{y}" r="7" fill="{colour}"/>')
        text(x(k)-14,y-7,k,17,ink,'end','bold')
    text(28,382,'Each bar starts at the first accepted index. Divide the index by 1,048,576 to get the absolute reflectance floor.',16)
    text(28,409,'Derived from Spadaccia et al. (2023), Zenodo 7681502, CC BY 4.0. The instrument uncertainty remains unknown.',14,muted)
    return '\n'.join(out+['</g>','</svg>'])


if __name__ == '__main__':
    print(figure())
