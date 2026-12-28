"""A paired spatial summary from the two stamped branches."""
from foot_boundary import endpoint

def draw():
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 442" width="840" height="442" role="img">',
         '<title>Shared film shrinks from 110 sites to 56. Seventeen sites retain film only when washed first.</title>',
         '<rect width="840" height="442" fill="#fcfbf6"/>',
         '<g font-family="DejaVu Sans, sans-serif" fill="#143645">']
    def label(x,y,s,size=16):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>')
    def marker(x,y,kind):
        if kind==0:
            obj=f'<circle cx="{x}" cy="{y}" r="2.4" fill="#b5bdba"/>'
        elif kind==1:
            obj=f'<circle cx="{x}" cy="{y}" r="6" stroke="#2b7071" stroke-width="2" fill="none"/>'
        elif kind==2:
            obj=f'<circle cx="{x}" cy="{y}" r="7" fill="#155b62"/>'
        else:
            obj=f'<path d="M{x} {y-8}l8 8 -8 8 -8 -8Z" fill="#b34919"/>'
        svg.append(obj)
    label(44,34,'A wash before or after the stamp',23)
    for x,t in ((48,11),(468,12)):
        a,b=[endpoint(t,4,True,k)[-1] for k in (False,True)]
        assert (a<=b).all()
        shared=int((a>0).sum())
        label(x-4,70,f'{t} s   /   {shared} sites with film in both orders',17)
        svg.append(f'<g id="t{t}">')
        for i,(p,q) in enumerate(zip(a,b,strict=True)):
            col,row=divmod(i,13)
            kind=0 if q==0 else 3 if p==0 else 2 if p!=q else 1
            marker(x+20*col,340-20*row,kind)
        svg.append('</g>')
    for x,y,k,s in [(48,385,2,'Both orders, different thickness'),(468,385,3,'Wash first only'),
                    (48,416,1,'Both orders, equal thickness'),(468,416,0,'Clear in both orders')]:
        marker(x,y,k)
        label(x+18,y+5,s)
    return '\n'.join(svg+['</g>','</svg>',''])

if __name__=='__main__':
    print(draw(),end='')
