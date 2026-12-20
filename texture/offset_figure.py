"""Draw the two exhaustive 4 by 4 grids from the independently read report."""
from check_offsets import published

INK = '#123440'
ACCENT = '#965322'
SHADES = ('#f3f7f5','#e4f1ee','#d1e9e5','#b0dcd6','#82c7c0',
          '#54b0aa','#237f80','#135e63','#0a4048')


def draw(table):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="930" height="590" viewBox="0 0 930 590" role="img" aria-labelledby="head detail">',
           '<title id="head">How often did the two errors move in opposite directions?</title>']
    def alt(kind):
        return ' / '.join(' '.join(str(table[kind,str(i),str(j)][0][2])
                                     for i in range(4)) for j in range(4))
    svg.append('<desc id="detail">Counts out of eight by row. Fixed sites '+alt('sites')+
               '. Fixed blocks '+alt('blocks')+'.</desc>')
    svg.append('<rect width="930" height="590" fill="#ffffff"/>')

    def label(x,y,value,size=16,color=INK,bold=False,align='middle'):
        weight = 700 if bold else 400
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" '
                   f'font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}">{value}</text>')

    label(42,39,'When did the compact basis capture the change better?',25,bold=True,align='start')
    label(42,67,'Tiles with higher endpoint error and lower interaction error, out of eight.',17,align='start')
    for kind,x,heading,sub in [('sites',106,'Fixed sites','Change the compression grid'),
                               ('blocks',553,'Fixed blocks','Move the measurement sites')]:
        center = x+136
        label(center,111,heading,21,bold=True)
        label(center,135,sub)
        label(center,165,'Column within block',14)
        label(x-36,167,'Row',14)
        for j in range(4):
            label(x+34+68*j,192,j,16,bold=True)
            label(x-36,239+68*j,j,16,bold=True)
            for i in range(4):
                count = table[kind,str(i),str(j)][0][2]
                left,top = x+i*68,200+j*68
                border = f' stroke="{ACCENT}" stroke-width="3"' if i==j==0 else ''
                svg.append(f'<rect x="{left+3}" y="{top+3}" width="62" height="62" rx="5" '
                           f'fill="{SHADES[count]}"{border}/>')
                label(left+34,top+43,count,26,'#ffffff' if count>=6 else INK,bold=True)
        passed = sum(table[kind,str(i),str(j)][0][3] for i in range(4) for j in range(4))
        label(center,503,f'{passed} of 16 positions met the full rule',16,bold=True)
    svg.append(f'<rect x="45" y="534" width="14" height="14" rx="2" fill="none" stroke="{ACCENT}" stroke-width="3"/>')
    label(72,547,'Original corner. The full rule requires at least seven tiles and both pooled inequalities.',16,align='start')
    label(45,574,'Synthetic shading normals   /   Two-second replay   /   512 nights per tile',14,align='start')
    return '\n'.join(svg+['</svg>'])


if __name__=='__main__':
    print(draw(published()))
