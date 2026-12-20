"""Two scales of the support mismatch, reconstructed from fixed lighting rows."""
from fractions import Fraction as F
from math import log10
from pathlib import Path
from xml.sax.saxutils import escape

from verify_lit import check


def plot(text):
    gaps,losses,_,_,_ = check(text)
    ink,muted,green,purple = '#183649','#475b65','#006655','#754597'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 612" role="img">',
           '<title>Matching the area cut both errors and reversed which model won</title>',
           '<rect width="1040" height="612" fill="#fbfaf5"/>',
           '<g font-family="Arial, Helvetica, sans-serif">']
    def label(x,y,text,size=17,color=ink,bold=False,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(text)}</text>')
    def path(d,color,width):
        out.append(f'<path d="{d}" stroke="{color}" stroke-width="{width}" fill="none"/>')
    def x(value):
        return 253+(log10(float(value))+8)*151
    def symbol(xx,y,color,open_marker):
        out.append(f'<circle cx="{xx:.3f}" cy="{y}" r="6" stroke="{color}" '
                   f'stroke-width="2.5" fill="{"white" if open_marker else color}"/>')
    label(38,46,'Measuring the same patch cut both prediction errors',30,ink,True)
    label(38,79,'The reference always covers a 5 mm square. Only the prediction area changes.',19,muted)
    for i,name in enumerate(('Neural material','Fitted table')):
        color = (purple,green)[i]
        xx = 40+i*205
        path(f'M{xx} 117h26',color,5)
        label(xx+37,123,name,17,color,True)
    symbol(457,117,ink,False)
    label(473,123,'5 mm prediction',17,ink)
    symbol(688,117,ink,True)
    label(704,123,'Point prediction',17,ink)
    label(38,178,'Time and lamp group',16,muted,True)
    label(1000,178,'Error ratio',16,muted,True,'end')
    for i,digit in enumerate('⁸⁷⁶⁵⁴'):
        xx = 253+i*151
        path(f'M{xx} 192V499','#c8d5d5',1)
        label(xx,178,'10⁻'+digit,17,muted,False,'middle')
    for row,(t,g) in enumerate(((8,'plane'),(8,'outside'),(12,'plane'),(12,'outside'))):
        y = 218+79*row
        label(38,y+16,str(t)+' s',18,ink,True)
        label(104,y+16,'Planar' if g=='plane' else 'Off-plane',18)
        ref,match = losses[t,'reference',g],losses[t,'matched',g]
        assert ref[0]<ref[1] and match[1]<match[0]
        for j,color in enumerate((purple,green)):
            yy = y+j*23
            a,b = x(match[j]),x(ref[j])
            assert 253<a<b<857
            path(f'M{a:.3f} {yy}H{b:.3f}',color,2.5)
            symbol(a,yy,color,False)
            symbol(b,yy,color,True)
            label(1000,yy+6,f'{round(F(ref[j])/F(match[j])):,}×',17,color,True,'end')
    label(555,527,'Mean squared error in the light response to stamping  ·  Log scale',17,ink,True,'middle')
    label(38,565,'Lower is better. Ratios divide point error by matched error for the same model.',17,muted)
    label(38,592,'Synthetic film at 165 sites. Each score averages eight planar lamps or four off-plane lamps.',16,muted)
    return '\n'.join(out+['</g></svg>'])


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(plot(Path(__file__).with_name('lit.txt').read_text()))
