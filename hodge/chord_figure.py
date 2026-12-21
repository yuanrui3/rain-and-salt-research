"""Analytic limits for two initially coincident vertical normals."""
from math import sin, asin, radians


def limit(degrees,rho):
    gamma = max(0.,radians(degrees)-asin(rho))
    return 4*sin(gamma/2)**2


def draw():
    ink = '#152d3c'
    muted = '#436170'
    orange = '#ab4215'
    teal = '#066762'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="540" viewBox="0 0 1000 540">',
             '<title>Minimum endpoint error for a vanishing normal difference</title>',
             '<desc>At 45 degrees the limiting squared error drops from about 0.586 to zero as tolerance grows to 70.7 percent. At 15 degrees it reaches zero at 25.9 percent.</desc>',
             '<rect width="1000" height="540" fill="#fafbf7"/>',
             f'<g font-family="DejaVu Sans, sans-serif" fill="{ink}">']
    def line(x,y,u,v,color='#d3dcd9',dash='none'):
        parts.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-dasharray="{dash}"/>')
    def text(x,y,s,size=16,anchor='start',color=ink,bold=False):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}">{s}</text>')
    text(34,43,'When a tiny stored change still costs a large tilt',26,bold=True)
    text(34,76,'Both original normals point straight up. The recorded difference shrinks toward zero at a fixed elevation.',16)
    text(46,124,'Limiting mean squared endpoint error',16,bold=True)
    for i in range(7):
        y = 427-46*i
        line(94,y,684,y,muted if not i else '#d3dcd9')
        text(76,y+5,f'{i/10:.1f}',14,'end',muted)
    for i in range(6):
        x = 94+118*i
        text(x,452,f'{20*i}%',15,'middle')
    text(389,487,'Allowed error as a share of the stored change',16,'middle',bold=True)
    for deg,color,y in [(45,orange,174),(15,teal,289)]:
        rho0 = sin(radians(deg))
        xx = round(94+590*rho0,4)
        line(xx,151,xx,427,color,'4 5')
        points = [(i/500,limit(deg,i/500)) for i in range(501) if i/500<rho0]+[(rho0,0)]
        coords = ' '.join(f'{94+590*x:.4f},{427-460*z:.4f}' for x,z in points)
        parts.append(f'<polyline points="{coords}" stroke="{color}" stroke-width="4" fill="none"/>')
        parts.append(f'<circle cx="{xx}" cy="427" r="5" fill="{color}"/>')
        text(728,y,f'{deg}° elevation',20,color=color,bold=True)
        text(728,y+29,f'Zero near {rho0:.1%}',17,color=color)
        text(728,y+56,f'Starts at {limit(deg,0):.3f}',15,color=muted)
    text(34,522,'Each curve remains at zero beyond its dot. This is a geometric limit for a constructed pair.',15,color=muted)
    return '\n'.join(parts+['</g>','</svg>'])


if __name__=='__main__':
    print(draw())
