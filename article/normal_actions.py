"""A two-order example with actual rotations of unit normals."""
from math import cos,sin,radians


def scores(a,b):
    return 2-cos(radians(a))-cos(radians(b)),2-2*cos(radians(a-b))


def draw():
    blue,red,ink = '#006761','#A3431F','#153849'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="440" viewBox="0 0 960 440">',
           '<title>Two ways to miss the defrost response</title>',
           '<desc>The same six degree overshoot in both histories cancels in their difference. Two degree misses in opposite directions give smaller action loss and larger interaction loss.</desc>',
           '<rect width="960" height="440" fill="#F9FAF6"/>',
           '<g font-family="Arial, sans-serif" fill="#153849">']
    def label(x,y,s,size=16,weight=400,color=ink,align='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{align}">{s}</text>')
    def line(a,b,y,color,w):
        out.append(f'<path d="M{a} {y}H{b}" fill="none" stroke="{color}" stroke-width="{w}"/>')
    def x(t):
        return 516+17*t
    label(32,43,'A shared error can disappear in the comparison',26,700)
    label(32,75,'Both models start at the correct parked angle. The true normal after defrost points straight up.',17)
    label(32,119,'Predicted tilt',15,700)
    label(193,119,'Weather',15,700)
    for col,name in [(747,'Action'),(876,'Interaction')]:
        label(col,119,name,15,700,ink,'middle')
    for t in (-12,-8,-4,0,2,6):
        v = x(t)
        label(v,119,f'{t}°'.replace('-','−'),14,700 if t==0 else 400,ink,'middle')
        out.append(f'<path d="M{v} 130V334" stroke="{ink if t==0 else "#D3DFDF"}" stroke-width="{2 if t==0 else 1}"/>')
    line(32,926,230,'#B4C6C4',1)
    for i,(name,a,b,color) in enumerate([('Shared miss',6,6,red),('Opposite misses',2,-2,blue)]):
        mid = 180+103*i
        label(32,mid+5,name,16,700,color)
        for j,(order,start,finish) in enumerate([('Rain first',-12,a),('Cold first',-8,b)]):
            y = mid-20+40*j
            label(193,y+5,order,15)
            line(x(start),x(finish),y,color,3)
            out.append(f'<circle id="park{i}{j}" cx="{x(start)}" cy="{y}" r="5" fill="#F9FAF6" stroke="{color}" stroke-width="2"/>')
            out.append(f'<circle id="idle{i}{j}" cx="{x(finish)}" cy="{y}" r="6" fill="{color}"/>')
        for col,s in zip((747,876),scores(a,b)):
            label(col,mid+6,f'{s:.6f}',17,700,color,'middle')
    label(32,375,'Open circle = parked. Filled circle = predicted after defrost. The dark vertical line marks the target at 0°.',16)
    label(32,405,'Losses use squared vector lengths. Smaller is better. All angles are invented.',16)
    out.append('</g></svg>')
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    print(draw(),end='')
