"""Primary feasible fields and their contributions, with no optimization in the plot."""
from fractions import Fraction as F
from local_verify import HERE,validate,project
from local_score import recover_controls


def panel_data(text,controls):
    a,b,c,d,status = validate(text,*controls)['byte','all']
    it = iter(text.splitlines())
    assert next(it)=='case byte all'
    matrices = [[tuple(map(F,next(it).split()[3:])) for j in range(16)] for p in range(2)]
    panels = []
    for sign in (1,-1):
        fields = [[tuple(map(F,next(it).split()[-2:])) for j in range(16)] for p in range(2)]
        chosen = int(next(it).split()[2])
        points = fields[chosen]
        parts = [project(q,*p)/16 for q,p in zip(matrices[0],points)]
        if sign==1:
            assert a<=sum(parts)<=b
        else:
            assert c<=sum(parts)<=d
        panels.append((points,parts))
    return panels


def draw(panels):
    ink = '#173544'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="660" viewBox="0 0 1180 660">',
           '<title>Two candidate illumination fields across sixteen registered sites</title>',
           '<rect width="1180" height="660" fill="#faf9f5"/>',
           f'<g font-family="DejaVu Sans, sans-serif" fill="{ink}">']
    def label(x,y,s,size=16,anchor='start',bold=False):
        weight = 'bold' if bold else 'normal'
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
    def line(x,y,u,v,color,width=1):
        out.append(f'<line x1="{x:.3f}" y1="{y:.3f}" x2="{u:.3f}" y2="{v:.3f}" stroke="{color}" stroke-width="{width}"/>')
    label(28,40,'How each site contributes to the drift gap',27,bold=True)
    label(28,72,'Eight-bit frost, all 164 pairs. A dot at the center means overhead light. The rim is 45° from vertical.')
    label(28,100,'Each column is one registered site. Its light stays fixed across storms, weather orders, schedules and predictors.')
    for k,(points,parts) in enumerate(panels):
        largest = max(map(abs,parts))
        y = 145+225*k
        label(28,y,['Lower gap','Higher gap'][k],19,bold=True)
        label(1150,y,f'Sum × 10¹² = {float(sum(parts)*10**12):+.6g}',18,'end',True)
        base = y+145
        line(98,base,1150,base,'#94a9ae')
        label(80,base+5,'0',15,'end')
        label(80,base-44,f'{float(largest*10**12):.3g}',14,'end')
        label(80,base+53,f'{float(-largest*10**12):.3g}',14,'end')
        for j,((a,b),v) in enumerate(zip(points,parts)):
            x = 127+66*j
            cy = y+56
            label(x,y+21,str(j),13,'middle')
            out.append(f'<circle cx="{x}" cy="{cy}" r="23" stroke="#89a5ad" fill="#eef3f2"/>')
            line(x-23,cy,x+23,cy,'#c0d1d4')
            line(x,cy-23,x,cy+23,'#c0d1d4')
            u,w = x+23*float(a),cy-23*float(b)
            line(x,cy,u,w,ink,1.6)
            out.append(f'<circle cx="{u:.3f}" cy="{w:.3f}" r="3.7" fill="{ink}"/>')
            if v:
                line(x,base,x,base-48*float(v/largest),'#ad482c' if v>0 else '#17688c',18)
    label(28,596,'Each row has its own scale. Bars show contributions × 10¹² on the first reconstruction. Orange means more drift, blue less.',15)
    label(28,625,'Horizontal and vertical dot positions give the x and y slopes. Site numbers follow storage order.',15)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(panel_data((HERE/'local.txt').read_text(),recover_controls())))
