"""Render the analytic comparison directly from a verified visit archive."""
from math import ceil, floor, isfinite, log10
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = ('Independent','Commit','Preview','Clear')


def scale(maximum):
    if not maximum:
        return 1.
    step = 10**floor(log10(maximum))/2
    return ceil(maximum/step)*step


def cells(lines):
    values,flags = {},{}
    for line in lines:
        row = line.split()
        if row[1]!='analytic':
            continue
        mode = row[2]
        if row[0]=='terminal':
            key = mode,row[3],int(row[4])
            assert key not in flags
            flags[key] = int(row[6])>0
            continue
        if row[0]=='drift':
            key = mode,int(row[3]),'Gap'
        elif row[0]=='view':
            key = mode,int(row[4]),row[3]
        else:
            continue
        if key[1] in (8,14):
            value = float(row[6])
            assert key not in values and isfinite(value) and value>=0
            values[key] = 1000*value
    assert len(values)==24 and len(flags)==16
    for mode in NAMES:
        for period in (8,14):
            for label in ('Early','Late','Gap'):
                names = ('Early','Late') if label=='Gap' else (label,)
                failed = [flags[mode,name,j] for name in names for j in (0,1)]
                yield mode,period,label,values[mode,period,label],period==14 and any(failed)


def draw(lines):
    rows = list(cells(lines))
    limit = scale(max(row[3] for row in rows))
    dark,gray,cream = '#183745','#4f686f','#faf9f3'
    colors = {'Early':'#21679a','Late':'#167561','Gap':'#ac5022'}
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="690" viewBox="0 0 1200 690">',
           '<title>Comparing two recording schedules on the analytic film</title>',
           '<desc>For four coding rules, compare errors against the original stamp response with the difference between schedules. All bars share one scale.</desc>',
           f'<rect width="1200" height="690" fill="{cream}"/>','<g font-family="Arial,sans-serif">']

    def text(x,y,s,n=16,w=400,col=dark,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{n}" font-weight="{w}" fill="{col}">{s}</text>')

    text(40,46,'Can the time of a recording change the later stamp?',30,700)
    text(40,79,'Analytic film   /   Stamped minus untouched normal   /   RMS vector distance × 1,000',19)
    for x,(k,label) in zip((40,380,721),zip(colors,('Error with a visit at 3 s','Error with a visit at 7 s','Gap between the two responses'))):
        svg.append(f'<rect x="{x}" y="106" width="22" height="12" fill="{colors[k]}"/>')
        text(x+31,118,label,17,600)
    for x,title in ((232,'8 s   /   Mark present'),(727,'14 s   /   Original surface clear')):
        text(x,167,title,21,700)
        for i in range(5):
            tick = x+80*i
            svg.append(f'<path d="M{tick} 191V558" stroke="#d5dedb"/>')
            text(tick,582,f'{limit*i/4:.3g}',14,400,gray,'middle')
    for i,(name,sub) in enumerate(zip(NAMES,('Store each map','Update every time','Skip one update','Reset if vertical'))):
        text(40,224+95*i,name,19,700)
        text(40,247+95*i,sub,15,400,gray)
    for mode,t,kind,v,failed in rows:
        x = 232 if t==8 else 727
        y = 198+95*NAMES.index(mode)+23*list(colors).index(kind)
        width = 320*v/limit
        svg.append(f'<rect x="{x}" y="{y}" width="{width:.3f}" height="14" fill="{colors[kind]}"/>')
        text(f'{x+width+8:.3f}',y+13,f'{v:.4g}'+('*' if failed else ''),15,600)
    text(40,625,'A zero gap means that the two schedules agree. Both can still miss the uncompressed response.',17)
    note = ('* Writers disagreed at an exact half step. These terminal values describe the original writer only.'
            if any(r[-1] for r in rows) else 'The two spatial writers agreed on all analytic terminal payloads.')
    text(40,659,note,16,400,gray)
    return '\n'.join(svg+['</g>','</svg>'])


if __name__=='__main__':
    print(draw((HERE/'visit.txt').read_text().splitlines()))
