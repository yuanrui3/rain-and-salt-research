"""Illustrate two clipped histories that agree on every half-step."""
from fractions import Fraction as Q


def draw():
    a = ['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="415" viewBox="0 0 840 415">',
         '<title>One extra probe reveals a hidden response difference</title>',
         '<desc>Three unit pressures and two followed by zero produce identical depths on a half-step grid. At threshold two thirds their depths are one and two thirds.</desc>',
         '<rect width="840" height="415" fill="#f7f9f6"/>',
         '<g font-family="Arial, sans-serif" fill="#173947">']
    def label(x,y,text,size=16,weight=400,anchor='start',color='#173947'):
        a.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{text}</text>')
    def line(x,y,u,v,color,width=1,dash='none'):
        a.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    label(34,39,'A half-step grid can miss a difference',25,700)
    label(34,70,'Three ticks, cap 1. The two histories agree at thresholds 0, ½ and 1.',17)
    label(76,112,'Final depth',15,700)
    def point(t,y):
        return int(76+468*t),int(346-210*y)
    blue,red = '#006c78','#a84121'
    for value,name in [(Q(0),'0'),(Q(2,3),'⅔'),(Q(1),'1')]:
        x,y = point(0,value)
        line(x,y,544,y,'#c1ced1')
        label(58,y+5,name,16,400,'end')
    for t,name in [(Q(0),'0'),(Q(1,2),'½'),(Q(2,3),'⅔'),(Q(1),'1')]:
        x,y = point(t,0)
        line(x,130,x,y,'#758a90' if name=='⅔' else '#c1ced1',1,'4 4')
        label(x,y+24,name,16,700 if name=='⅔' else 400,'middle')
    label(310,399,'Yield threshold',16,700,'middle')
    for k,color in [(3,blue),(2,red)]:
        pts = sorted({Q(0),Q(1,2),Q(2,3),Q(1)})
        points = ' '.join('%d,%d'%point(t,min(1,k*(1-t))) for t in pts)
        dash = 'none' if k==3 else '8 5'
        a.append(f'<polyline id="ticks{k}" points="{points}" fill="none" stroke="{color}" stroke-width="4" stroke-dasharray="{dash}"/>')
    for x,y in [(76,136),(310,136),(544,346)]:
        a.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="white" stroke="#173947" stroke-width="3"/>')
    for y,col in [(136,blue),(206,red)]:
        a.append(f'<circle cx="388" cy="{y}" r="6" fill="{col}" stroke="white" stroke-width="2"/>')
    line(388,145,388,197,'#173947',2)
    label(590,346,'The gap is ⅓.',16,700)
    label(590,130,'Pressures by tick',16,700)
    for y,col,txt,dash in [(166,blue,'1, 1, 1','none'),(199,red,'1, 1, 0','8 5')]:
        line(590,y,630,y,col,4,dash)
        label(646,y+6,txt,17,700,'start',col)
    label(590,265,'Probe at ⅔',18,700)
    label(590,296,'The first stays at 1.',16)
    label(590,321,'The second falls to ⅔.',16)
    a.append('</g></svg>')
    return '\n'.join(a)+'\n'


if __name__=='__main__':
    print(draw(),end='')
