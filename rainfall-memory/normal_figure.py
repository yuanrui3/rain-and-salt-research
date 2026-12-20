"""Regenerate the registered ridge and trough schematic as SVG."""
from relief_normals import X, W, area_terms, mean, squared, delta, Q

INK, SUB, GREY = '#132f41', '#425e70', '#cad9dc'
TEAL, RUST = '#006c66', '#a44917'


def draw():
    items = ['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="460" '
             'viewBox="0 0 920 460" role="img" aria-labelledby="title desc">',
             '<title id="title">The same ridge can stay still or turn into a trough</title>',
             '<desc id="desc">Both normal distributions are unchanged. The trough reverses '
             'the tilt at both fixed positions, giving a squared change of 1.44.</desc>',
             '<rect width="920" height="460" fill="white"/>']
    def text(x,y,words,size=16,color=INK,strong=False,align='start'):
        items.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" '
                     f'font-weight="{700 if strong else 400}" fill="{color}" text-anchor="{align}">{words}</text>')

    def profile(center, ridge, color):
        # Horizontal run 104, height 78. Arrows sit at facet midpoints.
        base, top = 300, 222
        end, middle = (base,top) if ridge else (top,base)
        items.append(f'<path d="M {center-104} {end} L {center} {middle} L {center+104} {end} '
                     f'V 319 H {center-104} Z" fill="{color}" opacity="0.09"/>')
        items.append(f'<polyline points="{center-104},{end} {center},{middle} {center+104},{end}" '
                     f'fill="none" stroke="{color}" stroke-width="3"/>')
        normals = (W,X) if ridge else (X,W)
        for k,normal in enumerate(normals):
            x,y = center-52+104*k,261
            dx,dy = int(normal[0]*60),-int(normal[2]*60)
            items.append(f'<path d="M{x} 170 V320" stroke="{GREY}" stroke-dasharray="4 5"/>')
            items.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')
            items.append(f'<path d="M{x} {y} l{dx} {dy}" stroke="{color}" stroke-width="3"/>')
            items.append(f'<path d="M{x+dx} {y+dy} l{-dx//5+dy//10} {-dy//5-dx//10} '
                         f'l{-dy//5} {dx//5} Z" fill="{color}"/>')
            text(x,343,('A','B')[k],15,SUB,True,'middle')
        return normals

    text(32,40,'The same normals can move to different places',27,INK,True)
    text(32,70,'Arrows show the unit normals at fixed positions A and B. Each slope has magnitude 3/4.',17,SUB)
    for x in (312,608):
        items.append(f'<path d="M{x} 102 V428" stroke="{GREY}"/>')
    before = (W,X)
    for i,(center,title,ridge,col) in enumerate([(164,'First visit',True,INK),
                                                (460,'Later · unchanged',True,TEAL),
                                                (756,'Later · reversed',False,RUST)]):
        text(center,125,title,19,col,True,'middle')
        field = profile(center,ridge,col)
        assert mean(field)==mean(before) and area_terms(field)==area_terms(before)
        text(center,153,'Area ratio 1.25',16,SUB,False,'middle')
        value = sum(squared(delta(a,b)) for a,b in zip(before,field))/2
        assert value==(Q(36,25) if not ridge else 0)
        text(center,387,'Reference' if i==0 else 'Mean squared change',16,SUB,False,'middle')
        text(center,418,'Ridge' if i==0 else f'{float(value):.2f}',23,col,True,'middle')
    return '\n'.join(items+['</svg>'])


if __name__=='__main__':
    print(draw())
