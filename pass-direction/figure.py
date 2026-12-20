"""Trace the exact upper envelope between offset breakpoints on the LKT plot."""
from fractions import Fraction as F
from itertools import combinations
from xml.etree.ElementTree import fromstring
from study import observations, read
from offset import constraints, solve
from audit import fitted


def curve(rows,convex):
    lines = {}
    for a,b,_ in constraints(rows,convex):
        lines[b] = max(lines.get(b,a),a)
    points = {F(-16),F(20)}
    for m,n in combinations(lines,2):
        b = (lines[m]-lines[n])/(n-m)
        if -16<b<20:
            points.add(b)
    trace = []
    for t in sorted(points):
        y = max(a+m*t for m,a in lines.items())
        assert y==fitted(rows,convex,t) and 0<=y<=25
        if len(trace)>=2:
            (p,u),(q,v) = trace[-2:]
            if (v-u)*(t-q)==(y-v)*(q-p):
                trace.pop()
        trace.append((t,y))
    d,l,h,_ = solve(rows,convex)
    assert [t for t,y in trace if y==d]==sorted({l,h})
    return trace


def chart():
    rows = observations(dict(read())['LKT'],'rounded','positive')
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520" role="img" aria-labelledby="title desc">',
             '<title id="title">LKT plot. The best offset changes sign with the assumed damage curve.</title>',
             '<desc id="desc">For nonincreasing volume the minimum tolerance is 3 litres at offsets from minus 8 to minus 1. Adding convexity raises the minimum to 13.775 litres at a positive offset of 7.675 litres.</desc>',
             '<rect width="900" height="520" fill="#f6f8f8"/>',
             '<g fill="#18303b" font-family="Arial, sans-serif">']
    def label(x,y,text,size=16,style=''):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" {style}>{text}</text>')
    def xy(t,y):
        return round(412+21*t),round(430-13*y)
    label(28,38,'The best offset changes sign with the assumed damage curve',24,'font-weight="bold"')
    label(28,68,'LKT plot  ·  after passes 1–40  ·  printed rounding allowed',17)
    label(76,94,'Minimum extra tolerance per observation (L)',15)
    for val in range(0,26,5):
        y = xy(0,val)[1]
        lines.append(f'<path d="M76 {y}H832" stroke="#c3cfd4"/>')
        label(61,y+5,str(val),15,'text-anchor="end"')
    for val in range(-16,21,4):
        x = xy(val,0)[0]
        shade = '#687f89' if val==0 else '#d9e1e4'
        lines.append(f'<path d="M{x} 105V430" stroke="{shade}"/>')
        label(x,454,str(val),15,'text-anchor="middle"')
    label(454,493,'Volume offset added after uphill passes (L)',18,'text-anchor="middle"')
    for convex,ink in [(True,'#924513'),(False,'#006960')]:
        nodes = curve(rows,convex)
        coords = ' '.join('%d,%d'%xy(t,y) for t,y in nodes)
        dash = '' if convex else 'stroke-dasharray="11 5"'
        lines.append(f'<polyline points="{coords}" fill="none" stroke="{ink}" stroke-width="4" {dash}/>')
        for t,y in nodes:
            if y==min(v for _,v in nodes):
                x,z = xy(t,y)
                lines.append(f'<circle cx="{x}" cy="{z}" r="6" fill="{ink}"/>')
    label(238,132,'Nonincreasing and convex',17,'font-weight="bold" fill="#924513"')
    label(576,182,'Minimum at +7.675 L',16,'text-anchor="middle" fill="#924513"')
    label(125,328,'Nonincreasing',17,'font-weight="bold" fill="#006960"')
    label(317,418,'Minimum from −8 to −1 L',16,'text-anchor="middle" fill="#006960"')
    lines.append('</g></svg>')
    text = '\n'.join(lines)
    fromstring(text)
    return text


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(chart())
