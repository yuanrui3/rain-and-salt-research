"""Create the timing-pair figure from the verified primary row."""
from decimal import Decimal
from pathlib import Path
from xml.sax.saxutils import escape


def gaps(report):
    fields, = [line.split() for line in report.splitlines()
               if line.startswith("difference ice_order main ")]
    assert fields[6:] == ['main','both','both']
    same,opposite,free = map(Decimal,fields[3:6])
    if abs(free-(same+opposite)/2) > Decimal('1e-14'):
        raise ValueError('inconsistent midpoint')
    return [v*10**6 for v in (same,free,opposite)]


def figure(values):
    ink,light,teal,clay = '#153446','#48606b','#006c69','#a14523'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 582" role="img">',
           '<title>Changing checkpoint pairing reverses the thickness error ranking.</title>',
           '<rect width="1000" height="582" fill="#fbfbf8"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,s,size=16,fill=ink,weight=400,anchor='middle'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{escape(s)}</text>')
    def line(x,y,u,v,color,width=1):
        out.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" '
                   f'stroke="{color}" stroke-width="{width}"/>')
    label(42,41,'How the two histories are paired changes which fit wins',28,ink,700,'start')
    label(42,72,'Each history uses each checkpoint half the time. Rows show wet-first timing and columns show dry-first timing.',16,light,400,'start')
    positions = (205,520,835)
    for x,title,pct in zip(positions,('Matched','Independent','Opposite'),(50,25,0)):
        label(x,118,title,21,ink,700)
        for j,name in enumerate(('Early','Late')):
            label(x-36+72*j,146,name,15,light)
            label(x-85,177+40*j,name,15,light,400,'end')
            for i in range(2):
                p = pct if i==j else 50-pct
                color = {0:'#e5ebeb',25:'#8bc9c1',50:teal}[p]
                u,v = x-72+72*i,151+40*j
                out.append(f'<rect x="{u}" y="{v}" width="70" height="38" fill="{color}" rx="3"/>')
                label(u+35,v+25,f'{p}%',16,'white' if p==50 else ink,700)
    line(42,255,958,255,'#c6d4d4')
    label(42,289,'Thickness response error, higher weight minus lower weight',21,ink,700,'start')
    label(958,289,'Units of 10⁻⁶ mm',16,light,400,'end')
    for tick in (0,-10,-20):
        y = 350-7*tick
        label(86,y+5,str(tick).replace('-','−'),15,light,400,'end')
        line(100,y,948,y,light if tick==0 else '#d6dede',1.5 if tick==0 else 1)
    points = [(x,round(350-7*float(v),2)) for x,v in zip(positions,values)]
    for (x,y),(u,v) in zip(points,points[1:]):
        line(x,y,u,v,ink,2)
    for (x,y),d in zip(points,values):
        col = teal if d<0 else clay
        out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{col}" stroke="white" stroke-width="2"/>')
        label(x,y-14,f'{d:+.2f}'.replace('-','−'),18,col,700)
    label(943,331,'Lower weight wins above zero',16,clay,700,'end')
    label(108,468,'Higher weight wins below zero',16,teal,700,'start')
    label(42,558,'164 synthetic storm pairs. Both fits have larger errors than the uncorrected solver in all three comparisons.',16,light,400,'start')
    return '\n'.join(out+['</g>','</svg>'])


if __name__ == '__main__':
    report = Path(__file__).with_name('results.txt').read_text('ascii')
    print(figure(gaps(report)))
