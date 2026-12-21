"""One analytic arc, deliberately enlarged for illustration."""
from math import cos, sin, pi, hypot


def points(b):
    return [(0,1),(-sin(b),cos(b)),(-sin(b)/2,(1+cos(b))/2),
            (-sin(b/2),cos(b/2))]


def errors(b,t):
    return [hypot(x+sin(t),y-cos(t)) for x,y in points(b)]


def draw():
    b = pi/3
    colors = ['#276394','#a24d28','#157568','#73479e']
    ink = '#1a3944'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="632" viewBox="0 0 1160 632">',
           '<title>One compressed observation, four possible answers</title>',
           '<desc>The chord midpoint gives the smallest worst error if the estimate is a vector. The arc midpoint is optimal if the first normal stays fixed and the second must have length one.</desc>',
           '<rect width="1160" height="632" fill="#fbfaf4"/>','<g font-family="Arial,sans-serif">']

    def label(x,y,text,size=16,weight=400,color=ink,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{text}</text>')

    def line(xy,color,width=1.3):
        p = ' '.join(f'{x:.3f},{y:.3f}' for x,y in xy)
        out.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}"/>')

    label(42,48,'The same observation permits a whole arc of answers',29,700)
    label(42,82,'Illustration at 60°. The byte example uses about 1.34°. Only the error at one site is shown.',17)
    label(42,134,'Candidate second endpoint',20,700)
    label(605,134,'Error in the signed change',20,700)
    label(42,161,'Add the fixed first normal to each answer.',15)
    label(605,161,'Euclidean distance, with smaller values better.',15)
    p = [(440+350*x,222+350*(1-y)) for x,y in points(b)]
    for v in p[:2]:
        line([(440,572),v],'#bac6c7')
    line(p[:2],'#73888a',2)
    line([(440-350*sin(b*i/160),222+350*(1-cos(b*i/160))) for i in range(161)],ink,2.6)
    for i,(x,y) in enumerate(p):
        out.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="7" fill="{colors[i]}"/>')
    label(457,227,'Raw',16,700,colors[0])
    label(53,426,'Restore flag',16,700,colors[1])
    label(306,333,'Chord midpoint',16,700,colors[2])
    label(89,248,'Arc midpoint',16,700,colors[3])
    for i in range(5):
        y = 472-i*65
        line([(630,y),(1090,y)],'#d5dcdb')
        label(616,y+5,f'{i/4:g}',14,400,ink,'end')
        label(630+115*i,497,f'{i/4:g}',14,400,ink,'middle')
    for i,col in enumerate(colors):
        line([(630+460*j/200,472-260*errors(b,b*j/200)[i]) for j in range(201)],col,2.7)
    label(860,527,'True angle as a fraction of the arc',16,400,ink,'middle')
    label(605,568,'At zero the curves show limiting errors.',15)
    label(605,592,'The hidden endpoint must lie strictly above zero angle.',15)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    print(draw())
