"""Draw two feasible error distributions against one fixed joint-win region."""
from fractions import Fraction
from pathlib import Path
from xml.sax.saxutils import escape

from calibrate import controls
from cells import envelopes


def figure(fields,report):
    a,b = envelopes(fields,128,-1)
    parts = [line.split() for line in report.splitlines() if line.startswith('neural 128 any ')]
    assert [row[3] for row in parts]==['low','high']
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 690" role="img">',
           '<title>Both plots have uniform axis distributions. Neural joint wins differ.</title>',
           '<rect width="1000" height="690" fill="#fcfbf7"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    ink,gray,win,uncertain,mark = '#193444','#465967','#90cfbb','#4f9a8e','#862e18'
    def label(x,y,value,size=16,color=ink,weight=400,anchor='middle'):
        out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'fill="{color}" font-weight="{weight}">{escape(value)}</text>')
    label(38,42,'Same horizontal and vertical errors, paired differently',29,ink,700,'start')
    label(38,74,'The neural material has smaller error on both channels at both times only inside the green region.',18,gray,400,'start')
    for k,row in enumerate(parts):
        left = 90+470*k
        x0,y0 = left+180,345
        cols = list(map(int,row[-1].split(',')))
        assert sorted(cols)==list(range(256))
        hits = [sum(g[i][j] for i,j in enumerate(cols)) for g in (a,b)]
        assert hits[0]==hits[1] and list(map(Fraction,row[4:6]))==[Fraction(h,256) for h in hits]
        label(x0,126,f'{hits[0]} of 256 occupied cells inside',22,ink,700)
        label(x0,149,('No four-way win','Four-way win in 48.05% of draws')[k],16,gray)
        out.append(f'<g transform="translate({left},525) scale(1.40625,-1.40625)">')
        out.append('<rect width="256" height="256" fill="#e5ebed"/>')
        for v,color in ((b,uncertain),(a,win)):
            runs = []
            for i,col in enumerate(v):
                start = None
                for j,flag in enumerate(col+[0]):
                    if flag and start is None:
                        start = j
                    if not flag and start is not None:
                        runs.append(f'M{i} {start}h1V{j}h-1Z')
                        start = None
            out.append(f'<path d="{"".join(runs)}" shape-rendering="crispEdges" fill="{color}"/>')
        out.append('<path d="M0 128H256M128 0V256" stroke="#739092" stroke-width=".65" stroke-dasharray="3 3"/>')
        out.append('<rect width="256" height="256" fill="none" stroke="#799395" stroke-width=".7"/>')
        out.append(f'<path d="{"".join(f"M{i} {j}h1v1h-1Z" for i,j in enumerate(cols))}" '
                   f'fill="{mark}" stroke="{mark}" stroke-width="1.15" stroke-linejoin="round"/>')
        out.append('</g>')
        for delta,tick in ((-180,'−2.5'),(0,'0'),(180,'+2.5')):
            label(x0+delta,549,tick,15,gray)
            label(left-12,y0-delta+5,tick,15,gray,400,'end')
        label(x0,574,'Horizontal shift (mm)',16,gray)
    out.append('<text transform="translate(24 345) rotate(-90)" text-anchor="middle" fill="#465967" font-size="16">Vertical shift (mm)</text>')
    out.append(f'<rect x="39" y="602" width="14" height="14" fill="{mark}"/>')
    label(65,615,'Red marks show equal probability in one cell per row and column. Marks enlarged for visibility.',17,ink,400,'start')
    label(39,646,'Independent shifts give 27.69–27.72% joint wins. Dark green cells straddle the boundary or remain unresolved.',16,gray,400,'start')
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    fields,_,_ = controls()
    print(figure(fields,Path(__file__).with_name('results.txt').read_text('ascii')))
