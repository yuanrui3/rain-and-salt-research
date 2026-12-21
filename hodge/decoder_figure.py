"""Two fixed-factor contrasts against the same Linear reconstruction."""
from decoder_cross import HERE, parse_cross, tag


def draw(rows):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="575" viewBox="0 0 1120 575">',
           '<title>Changes in endpoint and response RMS from switching decoder or payload</title>',
           '<desc>Switching decoder yields 72 trade-offs. Switching encoded bytes alone changes 46 cases, with all four directions represented. The scales differ.</desc>',
           '<rect width="1120" height="575" fill="#fcfbf6"/>',
           '<g font-family="Arial, sans-serif" fill="#163544">']

    def text(x,y,s,size=15,anchor='start',weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">{s}</text>')

    text(38,40,'Which part of the reconstruction changed?',26,weight=700)
    text(38,70,'Differences from the Linear method in billionths of RMS vector error. Left and down mean smaller errors.',17)
    for x, label, title, note, xt, yt, ink in (
        (90, 'LA', 'Change the decoder', '72 trade-offs, 90 ties', (-80,-60,-40,-20,0,20), (-30,0,30,60,90,120,150), '#006b69'),
        (635, 'AL', 'Change the payload', '46 scale changes, 116 ties', (-2,0,2,4,6), (-4,-2,0,2,4,6,8), '#a74522')):
        text(x,115,title,20,weight=700)
        text(x,140,note,16)
        def X(value):
            return x+416*(value-xt[0])/(xt[-1]-xt[0])
        def Y(value):
            return 439-274*(value-yt[0])/(yt[-1]-yt[0])
        for v in yt:
            colour = '#63828a' if v==0 else '#d9e2df'
            svg.append(f'<path d="M{x} {Y(v):.2f}h416" stroke="{colour}"/>')
            text(x-9,Y(v)+5,str(v),14,'end')
        for v in xt:
            colour = '#63828a' if v==0 else '#d9e2df'
            svg.append(f'<path d="M{X(v):.2f} 165v274" stroke="{colour}"/>')
            text(X(v),461,str(v),14,'middle')
        text(x+208,493,'Change in endpoint error',16,'middle')
        svg.append(f'<text transform="translate({x-54} 302) rotate(-90)" font-size="16" text-anchor="middle">Change in response error</text>')
        count = 0
        for row in rows:
            if tag(row,label,'LL')=='TT':
                continue
            dx,dy = [(row[label+k]-row['LL'+k])*1e9 for k in ('_E','_D')]
            assert xt[0]<dx<xt[-1] and yt[0]<dy<yt[-1]
            svg.append(f'<circle cx="{X(dx):.2f}" cy="{Y(dy):.2f}" r="4.6" fill="{ink}" fill-opacity="0.55"/>')
            count += 1
        assert count == (72 if label=='LA' else 46)
    text(38,545,'The right panel uses a finer scale. Each dot is one comparison. Repeated values overlap. Ties are omitted.',16)
    return '\n'.join(svg+['</g>','</svg>'])


if __name__ == '__main__':
    print(draw(list(parse_cross((HERE/'decoder.txt').read_text().splitlines()))))
