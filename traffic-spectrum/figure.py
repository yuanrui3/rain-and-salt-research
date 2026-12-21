"""Original survey graph and RMS intervals. Pass numbers are categorical labels."""
from bounds import schedules, interval


def render():
    navy, teal, gold = '#16394a', '#006961', '#99440e'
    muted = '#445b67'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 434" width="1040" height="434" role="img" aria-labelledby="title desc">',
           '<title id="title">Which visits must disagree?</title>',
           '<desc id="desc">Graphs connect post-pass surveys on one plot. Comparing all successive visits forces disagreement. Skipping the three early visits permits zero disagreement on the retained visits.</desc>',
           '<rect width="1040" height="434" fill="#f6f8f6"/>',
           '<g font-family="Helvetica, Arial, sans-serif">']

    def label(x,y,text,size=15,color=navy,anchor='start',bold=False):
        weight = 'bold' if bold else 'normal'
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{text}</text>')

    def line(x,y,X,Y,color,width):
        out.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{color}" stroke-width="{width}"/>')

    def dot(x,y,fill,edge,r=5):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{edge}" stroke-width="2" fill="{fill}"/>')

    label(28,41,'What changes when early surveys are skipped?',27,bold=True)
    label(28,71,'Manual and photographic volume changes on the UAT plot, using the same 12-visit summary',17,muted)
    label(28,114,'Pairs compared',16,bold=True)
    label(200,114,'Survey after pass',16,bold=True)
    label(643,114,'Possible RMS disagreement (litres)',16,bold=True)
    records = dict(schedules())
    x = {p:207+34*i for i,p in enumerate(records['next'])}
    for p,u in x.items():
        label(u,140,p,14,muted,'middle')
    for tick in range(0,161,40):
        pos = 647+tick*2.15
        line(pos,150,pos,350,'#d4dfdd',1)
        label(pos,140,tick,14,muted,'middle')
    for j,(name,title) in enumerate([('next','All successive'),('table9','Table 9 successive'),('tens','Every tenth')]):
        y = 176+j*75
        visits = records[name]
        k, a, b, _, _ = interval(name,visits)
        color = teal if a>0 else gold
        label(28,y,title,16,bold=True)
        label(28,y+21,f'{k} pairs',14,muted)
        for left,right in zip(visits,visits[1:]):
            line(x[left],y,x[right],y,color,3)
        for p,u in x.items():
            if p in visits:
                dot(u,y,color,color)
            else:
                dot(u,y,'#f6f8f6','#94a3a6',4)
        start, end = [round(647+2.15*v,3) for v in (a,b)]
        line(start,y,end,y,color,5)
        for pos, v in ((start,a),(end,b)):
            dot(pos,y,color,color,4)
            label(pos,y+25,'0' if v==0 else f'{v:.2f}',15,color,'middle',True)
    line(28,371,1010,371,'#b8cdca',1)
    label(28,394,'Filled circles mark retained visits. Open circles mark skipped visits. Spacing follows survey order. Time gaps are unknown.',15,muted)
    label(28,417,'Bounds from the reported standard deviation alone. Derived from Ferenčík et al. (2022), Forests 13, 976, CC BY 4.0.',14,muted)
    return '\n'.join(out+['</g>','</svg>'])


if __name__ == '__main__':
    print(render())
