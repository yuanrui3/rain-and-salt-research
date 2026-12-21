"""Show changes in the attainable squared-drift gap at fixed direction counts."""
from pathlib import Path
from math import ceil,log10,floor
from assign_check import unpack


def draw(data):
    ink = '#162d3c'
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="790" viewBox="0 0 1100 790">',
             '<title>Range of drift gaps for all assignments of two light directions</title>',
             '<rect width="1100" height="790" fill="#fbfaf6"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="'+ink+'">']

    def label(x,y,text,size=16,anchor='start',bold=False):
        weight = 'bold' if bold else 'normal'
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}">{text}</text>')

    def line(x1,y1,x2,y2,color,width=1):
        lines.append(f'<line x1="{x1}" y1="{y1:.3f}" x2="{x2}" y2="{y2:.3f}" stroke="{color}" stroke-width="{width}"/>')

    label(32,44,'Can the same mix of light directions change the ranking?',26,bold=True)
    label(32,75,'Each bar spans the minimum to maximum gap at one fixed count of sites lit from direction Y.')
    label(32,101,'Above zero, the higher training weight gives more drift. Below zero, it gives less.')
    for row,frost in enumerate(['byte','continuous']):
        largest = max(abs(v) for group in ['all','omit30'] for r in data[frost,group] for v in r[2:4])
        raw = float(largest*10**12)
        unit = 10**(floor(log10(raw))-1) if raw else 1
        limit = max(1,ceil(raw/unit))*unit
        for col,group in enumerate(['all','omit30']):
            left,mid = 105+524*col,256+278*row
            kind = 'Eight-bit frost' if row==0 else 'Continuous frost'
            subset = 'all pairs' if col==0 else 'pair 30 omitted'
            label(left+200,mid-117,kind+' · '+subset,18,'middle',True)
            lines.append(f'<rect x="{left+188}" y="{mid-94}" width="24" height="188" fill="#f3e6c9"/>')
            for t in [-1,0,1]:
                y = mid-94*t
                line(left-9,y,left+409,y,'#7f9199' if t==0 else '#d9deda',2 if t==0 else 1)
                label(left-15,y+5,f'{t*limit:.3g}',14,'end')
            for k,_,a,b,_,_,status in data[frost,group]:
                x = left+25*k
                ya,yb = [mid-94*float(v*10**12)/limit for v in (a,b)]
                assert mid-94.001<=yb<=ya<=mid+94.001
                color = {'positive':'#ad482c','negative':'#196c88','mixed':'#68409b','unresolved':'#626669'}[status]
                line(x,ya,x,yb,color,5)
                for y in (ya,yb):
                    line(x-5,y,x+5,y,color,2)
                if k%4==0:
                    label(x,mid+114,str(k),14,'middle',k==8)
    label(550,689,'Sites lit from Y out of 16  ·  the remaining sites receive X',17,'middle',True)
    label(32,728,'Vertical scale shows the difference in mean squared drift × 10¹². Each row uses its own scale.',15)
    label(32,756,'Gold marks the equal split. Bars include rounding bounds. Their interiors need not be attainable.',15)
    return '\n'.join(lines+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(unpack(Path(__file__).with_name('assign.txt').read_text())))
