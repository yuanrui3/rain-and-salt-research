"""Plot pointwise severity and geometric extent on distinct labelled axes."""
from decimal import Decimal as D
from pathlib import Path


def extract(text):
    found = {}
    for line in text.splitlines():
        if line.startswith('| Both ') and len(line.split('|'))==9:
            label,size,empty,unique,worst,zero,span = [x.strip() for x in line.strip('|').split('|')]
            bits = int(label.split()[1])
            lo,hi = map(D,span.strip('[]').split(', '))
            assert 0<lo<=hi<=1 and hi-lo<=D('2e-15')
            assert bits not in found and 2<int(worst)<=10
            found[bits] = int(worst),(lo+hi)/2
    assert sorted(found)==[16,24,32,48]
    return sorted(found.items())


def draw(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 365" role="img">',
           '<title>How rounding affects the shared pond save</title>',
           '<desc>Each row gives the largest timestamp mismatch count and the length of the heat range where any forecast exceeds two mismatches. The second axis is logarithmic.</desc>',
           '<rect width="960" height="365" fill="#f8faf8"/>',
           '<g font-family="sans-serif" fill="#192f39">']
    def text(x,y,label,size=15,weight=400,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{label}</text>')
    text(27,35,'A small failure range can still break the guarantee',24,700)
    text(27,62,'Three synthetic forecasts   ·   721 observations each   ·   rounded boundaries and restored heats')
    text(27,100,'Bits',16,700)
    text(122,100,'Worst mismatch count',16,700)
    text(445,100,'Fraction of initial heat range above two mismatches',16,700)
    for i in range(0,11,2):
        x = 126+24*i
        color = '#ad572a' if i==2 else '#d3dddf'
        out.append(f'<path d="M{x} 118V285" stroke="{color}" stroke-dasharray="3 3"/>')
        text(x,306,str(i),14,400,'middle')
    for k,label in zip(range(0,13,3),['1','10⁻³','10⁻⁶','10⁻⁹','10⁻¹²'],strict=True):
        x = 908-37*k
        out.append(f'<path d="M{x} 118V285" stroke="#d3dddf"/>')
        text(x,306,label,14,400,'middle')
    for row,(p,(peak,fraction)) in enumerate(data):
        y = 138+43*row
        text(27,y+5,str(p),17,600)
        out.append(f'<rect x="126" y="{y-7}" width="{24*peak}" height="14" fill="#25596b"/>')
        text(136+24*peak,y+5,str(peak),16,600)
        x = 908+37*fraction.log10()
        out.append(f'<circle cx="{x:.3f}" cy="{y}" r="6" fill="#ad572a"/>')
        exponent = fraction.adjusted()
        mantissa = fraction.scaleb(-exponent)
        power = str(exponent).translate(str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
        side = 1 if x<780 else -1
        text(f'{x+side*13:.3f}',y+5,f'{mantissa:.2f} × 10{power}',15,500,
             'start' if side==1 else 'end')
    text(27,343,'The exact table guarantees at most two mismatches. The right axis uses a log scale and measures length, not play frequency.',14)
    return '\n'.join(out+['</g>','</svg>'])


if __name__=='__main__':
    print(draw(extract(Path(__file__).with_name('Results.md').read_text())))
