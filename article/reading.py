"""Draw the two candidate shifts using the published signed differences."""
from pathlib import Path
from html import escape

SITES=(0,1,4,7,11,13)


def patterns(source):
    rows=[line.split('|')[1:-1] for line in source.splitlines()
          if line.startswith(('| 0 |','| −1 |','| −2 |'))]
    assert len(rows)==3
    for i,(offset,a,b,site) in enumerate(rows):
        assert int(offset.replace('−','-'))==-i
        x,y=[list(map(int,s.split())) for s in (a,b)]
        assert len(x)==len(y)==6
        changed,=[j for j in range(6) if x[j]!=y[j]]
        assert SITES[changed]==int(site)
        yield changed


def draw(source):
    change=list(patterns(source))
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 492" width="1160" height="492" role="img" aria-labelledby="title desc">',
         '<title id="title">Which readings distinguish shifts of −15 and +7?</title>',
         '<desc id="desc">Losing site 4 throughout leaves two distinguishing readings at site 0. Losing site 4, then 0 twice, hides all three differences.</desc>']
    add=out.append
    ink='#183740'
    teal='#00685f'
    rust='#9c3c1c'
    def text(x,y,s,size=19,color=ink,bold=False,anchor='start'):
        add(f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')
    def box(x,y,w,h,color,r=0):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
    box(0,0,1160,492,'#faf9f5')
    text(40,44,'Can we distinguish past shifts of −15 and +7?',31,ink,True)
    text(40,77,'Three visits to six sites on the same synthetic surface. Both examples lose one site per visit.',21)
    for side in (0,1):
        x=40+side*555
        color=(teal,rust)[side]
        text(x,129,('Site 4 missing throughout','Sites 4, 0 and 0 missing in turn')[side],24,color,True)
        text(x,167,'Offset',18)
        for j,site in enumerate(SITES):
            text(x+114+72*j,167,str(site),19,ink,True,'middle')
        mask=[change[0]]*3 if side==0 else change
        count=0
        for t,d in enumerate(change):
            top=181+t*56
            text(x+25,top+31,('0','−1','−2')[t],21,ink,False,'middle')
            for j in range(6):
                left=x+82+72*j
                hidden=mask[t]==j
                differs=d==j
                count+=int(differs and not hidden)
                fill=('#f6ded2' if differs else '#e4e6e5') if hidden else (teal if differs else '#e4eeec')
                box(left,top,64,47,fill,5)
                if hidden:
                    add(f'<path d="M{left+48} {top+6} l10 10 m0 -10 l-10 10" stroke="{rust if differs else ink}" stroke-width="2.5"/>')
                text(left+32,top+32,'≠' if differs else '=',26,
                     rust if hidden and differs else '#ffffff' if differs else '#50666c',True,'middle')
        text(x,386,f'{count} visible differences',22,color,True)
    box(40,409,1080,1,'#cbd6d5')
    text(40,444,'Column numbers identify sites. Each cell compares the two signed roughness readings before masking.',20)
    text(40,473,'= Same reading',19)
    text(245,473,'≠ Different readings',19)
    text(470,473,'A corner cross marks a missing observation.',19)
    add('</svg>')
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    source=Path(__file__).resolve().parents[1]/'contact/ChangingLoss.md'
    print(draw(source.read_text()),end='')
