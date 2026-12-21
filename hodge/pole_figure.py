"""Plot all sites in their registered positions and the 30 single flags."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(lines):
    assert len(lines)==222 and lines[0].startswith('index x y flags ')
    for index,line in enumerate(lines[1:]):
        i,x,y,flags,*errors = line.split()
        assert int(i)==index and (int(x)+8)*13+int(y)+6==index
        yield index,int(x),int(y),int(flags),*map(float,errors)


def draw(rows):
    rows = list(rows)
    navy,green,red,muted = '#193443','#107367','#ae4921','#506d73'
    pale,deep,bg = '#e0e6df','#839aab','#fcfbf5'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="704" viewBox="0 0 1160 704">',
           '<title>Restoring exact vertical normals reduced overall error but increased local errors</title>',
           '<desc>All 221 sites at eight seconds. Among the 30 single flags, 14 response errors grew and 16 shrank. Every single-flag endpoint error fell.</desc>',
           f'<rect width="1160" height="704" fill="{bg}"/>','<g font-family="Arial,sans-serif">']

    def label(x,y,s,n=16,w=400,c=navy,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{n}" font-weight="{w}" text-anchor="{anchor}">{s}</text>')

    def path(x,y,a,b,c):
        svg.append(f'<path d="M{x} {y}L{a} {b}" stroke="{c}"/>')

    label(44,49,'A smaller error overall can hide a larger error at individual sites',28,700)
    label(44,82,'Analytic material   /   Commit   /   Second recording at 3 s   /   Stamp response at 8 s',18)
    label(44,142,'Where the correction acts',21,700)
    label(44,172,'All 221 sites, with the first reversal outlined.',16)
    label(634,142,'Response error at the 30 single flags',21,700)
    label(634,172,'Above the diagonal, the correction increases error.',16)
    for x in (-8,-4,0,4,8):
        label(302+26*x,551,str(x),14,400,muted,'middle')
    for y in (-6,-3,0,3,6):
        label(66,365-26*y,str(y),14,400,muted,'end')
    for tick in range(5):
        x,y = 695+100*tick,555-85*tick
        path(x,215,x,555,pale)
        path(695,y,1095,y,pale)
        label(x,580,f'{tick*.8:g}',14,400,muted,'middle')
        label(681,y+5,f'{tick*.8:g}',14,400,muted,'end')
    path(695,555,1095,215,muted)
    label(695,203,'Corrected × 1,000',15,600,muted)
    label(895,611,'Raw × 1,000',15,600,muted,'middle')
    improved,worse = [],[]
    for i,x,y,flags,a,b,c,d in rows:
        stroke = navy if i==70 else 'none'
        if flags in (1,2):
            assert a-b>1e-12 and abs(c-d)>1e-12 and max(c,d)<.0032
            color = red if d>c else green
            (worse if d>c else improved).append(i)
            svg.append(f'<circle cx="{695+125000*c:.3f}" cy="{555-106250*d:.3f}" r="5.7" fill="{color}" stroke="{navy if i==70 else bg}" stroke-width="{2.5 if i==70 else 1}"/>')
        else:
            color = deep if flags==3 else pale
        svg.append(f'<rect x="{291+26*x}" y="{349-26*y}" width="22" height="22" rx="3" fill="{color}" stroke="{stroke}" stroke-width="3"/>')
    assert (len(improved),len(worse),min(worse))==(16,14,70)
    for x,y,text,color in [(60,576,'Neither flag · 119',pale),(310,576,'Both flagged · 72',deep),
                            (60,606,'One flag, smaller error · 16',green),(310,606,'One flag, larger error · 14',red)]:
        svg.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="2" fill="{color}"/>')
        label(x+24,y+14,text,15)
    label(44,672,'At every single flag the endpoint error fell. The signed response compares the stamped and unstamped normals.',17)
    return '\n'.join(svg+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(read((HERE/'pole_sites.txt').read_text().splitlines())))
