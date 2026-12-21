"""Show every tested location and the two primary decisions."""
from swap import compute,PRIMARY,TOL


def figure(pairs,affected,data):
    colors = ['#d9dedf','#73a7a4','#b74518','#4c4593']
    ink,sub = '#152f38','#405760'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="922" height="554" viewBox="0 0 922 554">',
           '<title>One misplaced pair can remove one of two wins</title>',
           '<desc>The eight highlighted links on a 17 by 13 grid change one ordering. No single link changes both.</desc>',
           '<rect width="922" height="554" fill="#fafbf9"/>',
           '<g font-family="Arial, sans-serif">']

    def label(x,y,text,size=14,col=sub,weight=400,align='start'):
        out.append(f'<text x="{x}" y="{y}" fill="{col}" font-size="{size}" font-weight="{weight}" text-anchor="{align}">{text}</text>')

    label(28,38,'One misplaced pair can cost Split one of its two wins',25,ink,700)
    label(28,64,'Analytic stamp at 12 seconds, outgoing edges. Each link is a separate exchange of two reference records.',15)

    def xy(i):
        x,y = divmod(i,13)
        return 58+x*29,460-y*29

    dx = data[(*PRIMARY,'Split','Direct')][1]
    cx = data[(*PRIMARY,'Split','Cosine')][1]
    tally = [0]*4
    order = []
    for (u,v),d,c in zip(pairs,dx,cx,strict=True):
        assert min(d,c)<-TOL and abs(d)>TOL and abs(c)>TOL
        k = 2 if d>TOL else 3 if c>TOL else int((u,v) in affected)
        tally[k] += 1
        order.append((k,u,v))
    for k,u,v in sorted(order):
        x,y = xy(u)
        i,j = xy(v)
        width = (3,4,8,8)[k]
        out.append(f'<line x1="{x}" y1="{y}" x2="{i}" y2="{j}" stroke="{colors[k]}" stroke-width="{width}"/>')
    for i in range(221):
        x,y = xy(i)
        out.append(f'<circle cx="{x}" cy="{y}" r="2.5" fill="{ink}"/>')
    for x in range(0,17,2):
        label(58+29*x,485,str(x),13,align='middle')
    for y in range(0,13,2):
        label(40,465-29*y,str(y),13,align='end')
    label(290,511,'Surface grid, zero-based site indices',14,align='middle')
    label(575,124,'Which code beats Split?',20,ink,700)
    labels = ('Neither, always zero effect','Neither, stamp affects film','Direct only','Cosine only')
    for row,k in enumerate((2,3,1,0)):
        y = 163+row*42
        out.append(f'<rect x="575" y="{y-9}" width="24" height="7" fill="{colors[k]}"/>')
        label(610,y,labels[k],14,ink)
        label(886,y,str(tally[k]),17,ink,700,'end')
    label(610,329,'Both',15,ink,700)
    label(886,329,'0',17,ink,700,'end')
    label(575,387,'Every exchange preserves the film',15)
    label(575,410,'thickness on both branches at all',15)
    label(575,433,'nine observation times.',15)
    label(575,479,'145 eligible pairs across 221 sites',15,ink,700)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    print(figure(*compute()))
