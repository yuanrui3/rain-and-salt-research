"""Two error targets for the same eight windshield forecasts."""
from decimal import Decimal as D
from pathlib import Path

INK, MUTED, GRID = '#192f3b', '#415968', '#d9e1e3'
TEAL, RUST = '#00746c', '#aa4022'


def draw(source):
    scores = {}
    for line in source.splitlines()[2:]:
        fields = line.split()
        if fields[0]=='row' and fields[3]!='Replay':
            scores[tuple(fields[1:5])] = [D(fields[i])*10**6 for i in (5,8)]
    assert len(scores)==24
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="664" viewBox="0 0 1080 664" role="img" aria-labelledby="title desc">',
           '<title id="title">The scoring target changes the preferred material</title>',
           '<desc id="desc">For all eight forecasts the table is closer to analytic shading at the supplied frost. At the replay frost level the network wins four times under the original assignment and six times under all combinations. Panels have different scales.</desc>',
           '<rect width="1080" height="664" fill="#ffffff"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']

    def text(x,y,label,size=16,color=INK,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{label}</text>')

    def line(x,y,u,v,color=GRID,width=1):
        out.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{width}"/>')

    def mark(x,y,key):
        if key=='A':
            out.append(f'<rect x="{x-5:.3f}" y="{y-5}" width="10" height="10" fill="white" stroke="{INK}" stroke-width="2.4"/>')
        else:
            out.append(f'<circle cx="{x:.3f}" cy="{y}" r="6.5" fill="{TEAL if key=="positive" else RUST}"/>')

    text(32,44,'The scoring target changes the preferred material',30,INK,700)
    text(32,77,'Neural minus lookup error in the shaded response to defrost, in millionths of signal',19,MUTED)
    mark(39,111,'A')
    text(55,117,'Original assignment')
    mark(260,111,'positive')
    text(275,117,'All combinations, lookup wins',16,TEAL,600)
    mark(580,111,'negative')
    text(595,117,'All combinations, network wins',16,RUST,600)
    line(32,139,1048,139)
    text(32,179,'Step',16,MUTED,700)
    text(105,179,'Lights',16,MUTED,700)
    text(206,179,'Frost input',16,MUTED,700)
    for center,label in [(482,'Supplied-state target'),(870,'Replay target')]:
        text(center,178,label,21,INK,700,'middle')
    for offset,base,ticks in [(324,450,[0,100,200,300,400]),(902,18,[-30,-20,-10,0,10])]:
        for tick in ticks:
            x = offset+tick*(315/450 if base==450 else 6.5)
            line(x,217,x,579,MUTED if tick==0 else GRID,1.6 if tick==0 else 1)
            text(x,206,str(tick).replace('-', '−'),15,MUTED,400,'middle')
    for j in range(8):
        step = '2' if j<4 else '10'
        group = 'plane' if j%4<2 else 'outside'
        arm = 'WeatherFlag' if j%2==0 else 'Combined'
        y = 239+44*j+int(j>=4)*10
        if j%4==0:
            text(32,y+6,step+' s',17,INK,700)
        if j%2==0:
            text(105,y+6,group.title(),16,INK,600)
        text(206,y+6,'Omitted' if j%2==0 else 'Included',16,MUTED)
        if j in (1,3,5):
            line(32,y+22+(5 if j==3 else 0),1048,y+22+(5 if j==3 else 0),GRID,2 if j==3 else 1)
        for panel,(origin,scale,end) in enumerate([(324,D('.7'),694),(902,D('6.5'),1047)]):
            a,f = [scores[step,group,arm,k][panel] for k in ('A','F')]
            x,u = origin+scale*a,origin+scale*f
            assert origin-(0 if panel==0 else 195)<=min(x,u) and max(x,u)<end-48
            line(f'{x:.3f}',y-7,f'{u:.3f}',y+7,MUTED,1.6)
            mark(x,y-7,'A')
            shade = TEAL if f>0 else RUST
            mark(u,y+7,'positive' if f>0 else 'negative')
            text(end,y+6,f'{f:+.1f}'.replace('-', '−'),16,shade,700,'end')
    line(32,595,1048,595)
    text(32,621,'Panels use different scales. Numbers show means across all 16 pattern and grid combinations.',16,MUTED)
    text(32,646,'Both forecasts know the weather and event order. All rows reuse the same 512 synthetic nights.',16,MUTED)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(Path(__file__).with_name('cross_offset.txt').read_text()))
