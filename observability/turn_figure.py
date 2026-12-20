"""Reproduce a unit-vector illustration for the invented vertical comparison."""
from math import cos, degrees, sin
from xml.sax.saxutils import escape

from rate import primitive
from tangent_bound import integral


def figure():
    limit = float(primitive(1.,3))
    ink,muted,rule = '#132f39','#496370','#cfdbdb'
    green,red = '#007066','#ab4724'
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 508" width="1060" height="508" role="img" aria-labelledby="title desc">')
    print('<title id="title">Why a normal that turns cannot simply shrink</title>')
    print('<desc id="desc">In an invented loss comparison the unit normal stays above the tie height. A Euclidean relaxation allows shorter vectors, taking the lower limit below zero.</desc>')
    print('<rect width="1060" height="508" fill="#fbfbf8"/>')

    def label(x,y,s,size=15,color=ink,weight=400,anchor='start'):
        print(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-family="Arial,sans-serif" font-weight="{weight}" font-size="{size}">{escape(s)}</text>')

    def path(d,color=rule,width=1,dash='none',name=''):
        key = f' id="{name}"' if name else ''
        print(f'<path{key} d="{d}" stroke="{color}" stroke-width="{width}" fill="none" stroke-dasharray="{dash}" stroke-linecap="round"/>')

    def dot(x,y,c):
        print(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="5.5" fill="{c}" stroke="#fbfbf8" stroke-width="1.5"/>')

    label(35,42,'A turning normal keeps its length',28,ink,700)
    label(35,73,'Invented example  /  The table wins when the neural error minus the table error stays above zero.',17,muted)
    path('M35 93 H1025')
    path('M443 116 V458')
    label(35,132,'Reachable height',19,ink,700)
    label(478,132,'Lower bound on the squared-error difference',19,ink,700)

    x0,y0,r = 142,177,255
    x1,y1 = x0+r*sin(limit), y0+r*(1-cos(limit))
    tie = y0+.1*r
    floor = y0+r*limit
    # A meridian is sufficient because only the height enters this example.
    path(f'M{x0-r*sin(.495):.3f} {y0+r*(1-cos(.495)):.3f} A{r} {r} 0 0 1 {x0+r*sin(.495):.3f} {y0+r*(1-cos(.495)):.3f}',rule,2)
    path(f'M{x0} {y0+r} V{y0}',muted,2)
    path(f'M{x0} {y0+r} L{x1:.3f} {y1:.3f}',green,2.5)
    path(f'M{x0} {y0} A{r} {r} 0 0 1 {x1:.3f} {y1:.3f}',green,5,name='turn')
    path(f'M{x0} {y0} V{floor:.3f}',red,3,'5 6')
    path(f'M37 {tie:.3f} H398',ink,1.3,'3 5')
    dot(x0,y0,ink)
    dot(x1,y1,green)
    dot(x0,floor,red)
    dot(x0,y0+r,ink)
    label(125,169,'Start  1.000',14,ink,600,'end')
    label(248,182,f'Unit  {cos(limit):.3f}',15,green,700)
    label(398,222,'Tie height  0.900',14,ink,500,'end')
    path(f'M149 {floor:.3f} H186',red,1.2)
    label(212,263,f'Shortened  {1-limit:.3f}',15,red,700)
    path(f'M142 338 A94 94 0 0 1 {142+94*sin(limit):.3f} {432-94*cos(limit):.3f}',green,1.7)
    label(192,347,f'{degrees(limit):.2f}°',16,green,700)
    label(126,439,'Origin',14,muted,500,'end')

    def x(t):
        return 531+381*t/limit

    def y(v):
        return 164+445*(.20-v)

    for tick in (.2,.1,0.,-.1,-.2,-.3,-.4):
        pos = y(tick)
        path(f'M531 {pos:.2f} H915',ink if not tick else rule,1.4 if not tick else 1)
        label(518,pos+5,f'{tick:.1f}'.replace('-','−'),14,muted,400,'end')
    for t in (0,.1,.2,limit):
        label(x(t),456,'0' if not t else f'{t:.3f}',14,muted,400,'middle')
    path(f'M{x(.1):.2f} {y(0):.2f} V434',muted,1,'3 5')
    for key,color,fn in [('relaxed',red,lambda t:.16-1.6*t),
                         ('spherical',green,lambda t:.16-1.6*integral((0,0,1),0,t))]:
        coords = []
        for i in range(161):
            t = i*limit/160
            coords.append(f'{x(t):.3f} {y(fn(t)):.3f}')
        path('M'+' L'.join(coords),color,3.5,'9 6' if key=='relaxed' else 'none',key)
        dot(x(limit),y(fn(limit)),color)
        label(929,y(fn(limit))+5,f'{fn(limit):+.4f}'.replace('-','−'),16,color,700)
    label(745,183,'Unit normal',15,green,700)
    label(812,331,'Euclidean bound',15,red,700)
    label(929,y(0)+5,'Tie',14)
    label(723,487,'Allowed angular travel (radians)',15,muted,500,'middle')
    label(35,487,'Vertical section through the unit sphere',15,muted)
    print('</svg>')


if __name__ == '__main__':
    figure()
