"""A grid and paired dot plot from the checked records. No interpolation."""
from pathlib import Path

ROOT=Path(__file__).resolve().parent
def lines(name):
    return [s.split() for s in (ROOT/name).read_text().splitlines()[1:]]

def figure():
    ids=list(map(int,lines('linkage-swap.txt')[0][-1].split(',')))
    assert sorted(ids)==list(range(221))
    moved=[i for i,j in enumerate(ids) if i!=j]
    assert len(moved)==44
    scores=[(int(t),float(fields[0])*1e6,float(fields[1])*1e6)
            for t,name,k,*fields in lines('linkage-anchor.txt') if name=='neural' and k=='N']
    assert len(scores)==9
    dark='#162e42'
    blue='#126681'
    rust='#ab411c'
    gray='#506577'
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="498" viewBox="0 0 1040 498" role="img">',
         '<title>Subtracting the baseline creates error on clear surfaces</title>',
         '<desc>44 misplaced rows on a synthetic 17 by 13 grid. At 14 and 16 seconds the registered error is zero but the adjusted mismatch gives 108 millionths.</desc>',
         '<rect width="1040" height="498" fill="#fff"/>']
    def text(x,y,value,size=15,color=dark,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-family="sans-serif" font-weight="{weight}" text-anchor="{anchor}">{value}</text>')
    def dot(x,y,r,fill):
        out.append(f'<circle cx="{x:.4f}" cy="{y}" r="{r}" fill="{fill}"/>')
    text(30,39,'A baseline correction leaves an error after the film clears',26,dark,700)
    text(30,66,'Synthetic stamp experiment   /   Neural normal response error in millionths   /   Lower is better',16,gray)
    text(30,110,'44 of 221 rows misplaced',19,dark,700)
    text(30,135,'Each marked site moved one grid step.',15,gray)
    for i in range(221):
        x,y=divmod(i,13)
        dot(40+21*x,175+21*(12-y),6 if i in moved else 3,rust if i in moved else '#b0c4ce')
    text(30,469,'One fixed assignment across all nine times',15,gray)
    text(451,110,'Neural error at each observation',19,dark,700)
    dot(460,134,5,blue)
    text(473,139,'Correct IDs',15,blue)
    dot(615,134,5,rust)
    text(628,139,'Wrong IDs with baseline subtraction',15,rust)
    out.append('<rect x="439" y="376" width="563" height="68" fill="#fff0de"/>')
    for i in range(5):
        x=520+i*115
        out.append(f'<path d="M{x} 156 V444" stroke="#d4dfe3"/>')
        text(x,466,i*100,14,gray,400,'middle')
    for j,(t,a,b) in enumerate(scores):
        y=170+32*j
        text(494,y+5,f'{t} s',15,gray,400,'end')
        for offset,v,color in [(-5,a,blue),(5,b,rust)]:
            dot(520+v*1.15,y+offset,4.5,color)
    text(702,415,'Clear film at 14 and 16 s',16,rust,700)
    return '\n'.join(out+['</svg>'])

if __name__=='__main__':
    print(figure())
