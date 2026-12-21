"""Plot sampling dependence from the archived score rows."""
from allocation import read, summary, SITES, ROOT

INK, SUB, RULE = '#163545','#466170','#c7d7df'
A, B = '#8c4413','#066b66'


def draw(values):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="532" '
           'viewBox="0 0 1040 532" role="img" aria-labelledby="title desc">',
           '<title id="title">Where the probe falls within a block changes the comparison</title>',
           '<desc id="desc">Three positions favour Change and thirteen favour Level. '
           'The mean reverses as the placement benefit grows.</desc>',
           '<rect width="1040" height="532" fill="white"/>']
    def label(x,y,s,size=16,col=INK,strong=False,align='start'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-family="Arial, sans-serif" '
                   f'font-size="{size}" font-weight="{700 if strong else 400}" fill="{col}">{s}</text>')
    def line(x,y,u,v,col=RULE,w=1):
        out.append(f'<path d="M{x} {y} L{u} {v}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    def number(x):
        return f'{float(x):+.3f}'.replace('-','−')
    label(32,41,'The original corner favoured Change. Most positions favoured Level.',26,strong=True)
    label(32,73,'Normal interaction loss, Change minus Level, in millionths. The same encoded blocks are used throughout.',17,SUB)
    label(32,124,'Gap by position in a 4 × 4 block',20,strong=True)
    label(32,151,'Column increases to the right, row down.',16,SUB)
    for i in range(4):
        label(104+i*89,190,i,15,SUB,False,'middle')
        label(39,232+i*58,i,15,SUB,False,'middle')
    for u,v in SITES:
        gap = summary(values,((u,v),)).gap
        x,y = 61+u*89,200+v*58
        fill,col = ('#f9e4d5',A) if gap<0 else ('#d7efeb',B)
        border = INK if u==v==0 else 'white'
        out.append(f'<rect x="{x}" y="{y}" width="87" height="56" rx="3" fill="{fill}" '
                   f'stroke="{border}" stroke-width="2"/>')
        label(x+44,y+34,number(gap),17,col,True,'middle')
    label(32,465,'Negative favours Change',15,A,True)
    label(231,465,'Positive favours Level',15,B,True)
    label(32,496,'The outline marks the original sites.',16,SUB)
    line(454,109,454,500)
    label(490,124,'Why the average reverses',20,strong=True)
    label(490,151,'The two contributions add to the gap.',16,SUB)
    x = lambda v: 746+float(v)*410
    for t in (-.4,-.2,0,.2,.4):
        line(x(t),194,x(t),439,INK if t==0 else RULE)
        label(x(t),185,f'{t:+.1f}' if t else '0',14,SUB,False,'middle')
    for y,tag,sites in [(223,'Original corner',((0,0),)),(358,'All positions',SITES)]:
        _,_,mix,place,gap = summary(values,sites)
        label(490,y,tag,17,strong=True)
        for j,(value,key) in enumerate(((mix,'Mix'),(place,'Placement'),(gap,'Gap'))):
            yy = y+24+j*27
            label(490,yy+5,key,15,SUB)
            color = (A if value<0 else B) if j==2 else '#637d8b'
            line(x(0),yy,x(value),yy,color,12)
            right = value>0
            origin = x(value)+8 if right else x(value)-66
            out.append(f'<rect x="{origin-1}" y="{yy-10}" width="59" height="20" fill="white"/>')
            label(origin,yy+5,number(value),15,color,True)
    label(490,472,'Mix assumes a random allocation at fixed counts.',16,SUB)
    label(490,497,'Placement measures the gain from Level’s actual choices.',16,SUB)
    return '\n'.join(out+['</svg>'])


if __name__=='__main__':
    print(draw(read((ROOT/'scores.txt').read_text())[1]))
