"""Render the reported eight-second limits on a logarithmic axis."""
from math import log10
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH, HEIGHT = 1090, 665
ink, grey, grid = '#142e3c', '#435f6b', '#ced9d6'
palette = ('#006d68', '#bd4e21', '#634f93')


def figure(report):
    data = {}
    for line in report.splitlines()[1:]:
        time, channel, a, b, mode, limit, *_ = line.split()
        if time == '8':
            key = channel, a, b, mode
            assert key not in data
            data[key] = limit
    assert len(data) == 18
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
           f'width="{WIDTH}" height="{HEIGHT}" role="img">',
           '<title>Registration uncertainty at eight seconds</title>',
           '<desc>At a shared 2.5 mm displacement both materials still beat omission. '
           'With separate shifts both normal comparisons can reverse.</desc>',
           '<rect width="100%" height="100%" fill="#fbfcf8"/>']

    def text(x,y,value,size=15,colour=ink,weight=400,align='start'):
        svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica, Arial, sans-serif" '
                   f'font-size="{size}" fill="{colour}" font-weight="{weight}" '
                   f'text-anchor="{align}">{escape(value)}</text>')

    def axis(v):
        return 285+137*log10(v/.01)

    def line(x,y,x2,y2,colour,width=1):
        svg.append(f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" '
                   f'stroke="{colour}" stroke-width="{width}"/>')

    text(30,38,'How far can the reference move before a tie is possible?',26,ink,700)
    text(30,67,'Eight seconds after the start of the synthetic replay. Longer bars mean the ranking tolerates more displacement.',16,grey)
    text(30,112,'First method wins at zero',15,grey,700)
    text(285,109,'Offset per axis in mm · log scale',15,grey,700)
    for x, name, col in zip((804,912,1010), ('Shared','Separate','Local'), palette):
        text(x,111,name,15,col,700,'middle')
    for v in (.01,.1,1,10):
        x = axis(v)
        line(x,153,x,551,grid)
        text(round(x),144,f'{v:g}',14,grey,400,'middle')
    x = axis(2.5)
    line(x,153,x,551,'#7e6032',2)
    text(round(x),144,'2.5',14,'#7e6032',700,'middle')

    for group, (channel, title) in enumerate((('rough','ROUGHNESS'),('normal','NORMAL VECTOR'))):
        top = 177+199*group
        text(30,top,title,14,grey,700)
        for row, (a,b,label) in enumerate((('neural','omitted','Neural vs omission'),
                                          ('table','omitted','Table vs omission'),
                                          ('neural','table','Table vs neural'))):
            y = top+34+53*row
            text(30,y+5,label,16,ink,500)
            for j, mode in enumerate(('common','separate','local')):
                limit = data[channel,a,b,mode]
                reached = limit == 'through_one'
                v = 10 if reached else 10*int(limit.split(':')[1])/1048576
                assert .01 < v <= 10
                ty = y+10*(j-1)
                col = palette[j]
                line(285,ty,axis(v),ty,col,5)
                if reached:
                    svg.append(f'<path d="M696 {ty-5}l8 5 -8 5Z" fill="{col}"/>')
                text((804,912,1010)[j],y+5,'>10' if reached else f'{v:.3f}',16,col,700,'middle')
        line(30,top+167,1056,top+167,grid)
    text(30,582,'Shared uses one offset for both branches. Separate allows one per branch. Local allows one per branch and site.',15,grey)
    text(30,609,'Values use the first non-strict grid point, rounded to 0.001 mm. Arrows mark a strict ranking through the 10 mm limit.',15,grey)
    text(30,636,'These are sensitivity bounds for a bilinear reference field. They do not measure camera accuracy.',15,ink,600)
    return '\n'.join(svg+['</svg>'])+'\n'


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(figure(Path(__file__).with_name('results.txt').read_text(encoding='ascii')), end='')
