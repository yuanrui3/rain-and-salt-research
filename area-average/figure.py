"""Plot the winning material from the exact certified intervals."""
from fractions import Fraction as F
from pathlib import Path
from xml.sax.saxutils import escape


def chart(report):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 646" role="img">',
           '<title>Matching the area restores the table lead at all four endpoints</title>',
           '<rect width="1040" height="646" fill="#fbfaf5"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    ink, gray, table, neural = '#153445','#425968','#116956','#6944a0'
    def label(x,y,s,size=16,color=ink,bold=False,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                   f'fill="{color}" font-weight="{700 if bold else 400}">{escape(s)}</text>')
    def bar(x,y,width,color):
        out.append(f'<rect x="{x:.3f}" y="{y}" width="{width:.3f}" height="18" fill="{color}"/>')
    label(38,46,'Which material better predicts the stamp effect?',30,ink,True)
    label(38,79,'Each strip shows the lower mean squared error as the reference square widens.',19,gray)
    bar(40,104,26,table)
    label(76,119,'Fitted table',17,table,True)
    bar(228,104,26,neural)
    label(264,119,'Neural material',17,neural,True)
    label(488,119,'White circle = tie',16,gray)
    label(1000,119,'165 synthetic sites',16,gray,False,'end')
    scores = [s.split() for s in report.splitlines()[1:]]
    rows = [(t,ch) for t in ('8','12') for ch in ('rough','normal')]
    left, span = 266, 586
    for i in range(11):
        x = left+span*i/10
        out.append(f'<path d="M{x} 177V553" stroke="#c4d0d0" stroke-width="1"/>')
        label(x,170,str(i),16,gray,i==5,'middle')
    label(40,170,'Time and channel',16,gray,True)
    label(1000,170,'Tie width',16,gray,True,'end')
    for index,(t,ch) in enumerate(rows):
        top = 195+93*index
        name = 'Roughness' if ch=='rough' else 'Normal'
        label(38,top+31,t+' s',19,ink,True)
        label(94,top+31,name,18)
        for mode,dy in (('reference',0),('matched',27)):
            row, = [r for r in scores if r[:5]==[t,ch,'neural','table',mode]]
            y = top+dy
            label(left-10,y+14,'A' if not dy else 'B',15,gray,True,'end')
            if dy:
                assert row[6:8]==['+','-'] and F(row[5])>0
                bar(left,y,span,table)
                label(1000,y+14,'No tie',15,gray,False,'end')
            else:
                assert row[6]=='+-' and F(row[5])<0
                lo,hi,m = map(F,row[7].split(':'))
                assert 0<lo<hi<F(1,2) and m==1
                width, = {f'{float(z*10):.5f}' for z in (lo,hi)}
                cut = span*float((lo+hi)/2)
                bar(left,y,cut,table)
                bar(left+cut,y,span-cut,neural)
                out.append(f'<circle cx="{left+cut:.3f}" cy="{y+9}" r="4" '
                           f'fill="white" stroke="{ink}" stroke-width="1.3"/>')
                label(1000,y+14,width+' mm',16,ink,True,'end')
    x = left+span//2
    out.append(f'<path d="M{x} 178V532" stroke="#efa83c" stroke-width="2.5" stroke-dasharray="5 4"/>')
    label(x,568,'Reference square width (mm)  ·  Primary comparison at 5 mm',16,gray,True,'middle')
    label(38,602,'A    Point predictions against an area average',17,ink,True)
    label(530,602,'B    Same area for predictions and reference',17,ink,True)
    label(38,630,'The strips show the direction of the difference. The table below gives its size at 5 mm.',16,gray)
    return '\n'.join(out+['</g></svg>'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(chart(Path(__file__).with_name('results.txt').read_text()))
