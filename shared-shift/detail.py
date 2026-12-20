"""Magnify the centre of the fine grid only. All fractions use the full square."""
from pathlib import Path

from area import ranges
from corners import area, POINTS
from figure import atlas, paths, COLOURS
from study import active_fields
from verify import check


def crop(fields):
    # Keep the central 512 x 512 cells of the 8192 x 8192 map.
    # Evaluate corners at 1/16 using integer products without dividing by 256.
    return [{(x,y):225*f[0,0]+15*f[x,0]+15*f[0,y]+f[x,y]
             for x,y in POINTS} for f in fields]


def draw(fields, published):
    origin, records = check(published)
    assert origin == '++++'
    detail = crop(fields)
    bins = area(detail,8)
    lo,hi = ranges(bins,(0,1,2,3))['++++']
    assert (lo,hi) == records[12,'both_times','++++'][:2]
    image = atlas(detail)[2]
    assert int((image==1).sum()) == lo
    assert int((image==0).sum()) == int((image==4).sum()) == 0
    ink = '#142e3c'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="452" '
           'viewBox="0 0 950 452" role="img">',
           '<title>A closer view of the fitted table’s advantage near zero offset</title>',
           '<desc>A central crop of the fine grid contains every cell where the fitted '
           'table could win all four comparisons. The complete area denominator stays fixed.</desc>',
           '<rect width="950" height="452" fill="#f9faf7"/>']
    def text(x,y,s,size=16,bold=False,anchor='start'):
        weight = 700 if bold else 400
        svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica, Arial, sans-serif" '
                   f'font-size="{size}" fill="{ink}" font-weight="{weight}" '
                   f'text-anchor="{anchor}">{s}</text>')
    text(32,39,'Where does the fitted table win all four comparisons?',25,True)
    svg.append('<g transform="translate(91,76) scale(0.5625)" shape-rendering="crispEdges">')
    svg.extend(paths(image))
    svg.extend(['</g>','<rect x="91" y="76" width="288" height="288" fill="none" stroke="#405362"/>'])
    for delta,s in ((0,'−156.25'),(144,'0'),(288,'+156.25')):
        text(91+delta,387,s,14,anchor='middle')
        text(82,369-delta,s,14,anchor='end')
    text(235,418,'Reference offsets in µm',16,True,'middle')
    text(432,96,'16× view of the centre',21,True)
    text(432,127,'Each axis spans the central 312.5 µm of the original 5 mm.')
    text(432,151,'At zero offset, the table wins all four comparisons.')
    for i,(k,msg) in enumerate(((1,'Table wins on both channels at both times'),
                                (2,'Different winners across channels or times'),
                                (3,'Unresolved at this grid size'))):
        y = 198+32*i
        svg.append(f'<rect x="432" y="{y-13}" width="16" height="16" fill="{COLOURS[k]}" stroke="#516677"/>')
        text(460,y,msg)
    text(432,314,'Across the entire translation square',18,True)
    text(432,347,f'{lo:,} cells certify a four-way win for the table.')
    text(432,372,f'At most {hi-lo:,} additional cells could contribute.')
    text(432,397,'All those cells lie inside this crop.')
    return '\n'.join(svg+['</svg>'])+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(draw(active_fields(),Path(__file__).with_name('results.txt').read_text()),end='')
