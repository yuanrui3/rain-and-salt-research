"""Render two controlled comparisons from the continuous-reference rows."""
from decimal import Decimal as D
from pathlib import Path
from html import escape

HERE=Path(__file__).resolve().parent

def plot(lines):
    assert lines[0]=='target_dt prefix_dt coverage target_material ice_mm rough normal'
    assert lines[37]=='target_dt factor channel mean minimum maximum'
    values={}
    for line in lines[1:37]:
        dt,p,c,m,x,y,z=line.split()
        key=dt,p,c,m
        assert key not in values and dt in ('10','2','0') and p in ('10','2','0')
        assert c in ('fixed','matched') and m in ('reference','neural')
        values[key]=[D(x)*1000,D(y)*10**6,D(z)*10**6]
        assert all(value.is_finite() and value>=0 for value in values[key])
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="476" viewBox="0 0 960 476" role="img" aria-labelledby="title desc">',
         '<title id="title">The reference material changes the score for an unchanged forecast</title>',
         '<desc id="desc">Each row fixes a forecast. Bars compare its shading normal contrast error under analytic and neural targets. Changing the target leaves thickness error unchanged.</desc>',
         '<rect width="960" height="476" fill="#faf9f4"/>',
         '<g font-family="Arial, Helvetica, sans-serif" fill="#172f35">']
    def text(x,y,value,size=16,weight=400,color='#172f35',align='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{align}" fill="{color}">{escape(value)}</text>')
    colors=['#006b69','#a24927']
    text(30,36,'One forecast per row, two ways to score it',26,700)
    text(30,63,'Continuous reference dynamics   /   164 synthetic storm pairs   /   Lower error is better',16)
    for i,name in enumerate(['Analytic target','Neural target']):
        x=30+i*183
        out.append(f'<rect x="{x}" y="85" width="18" height="12" fill="{colors[i]}"/>')
        text(x+26,97,name,15,700)
    text(30,141,'Forecast inputs',16,700)
    text(321,141,'Thickness (µm)',16,700,align='middle')
    text(455,141,'Normal contrast error (×10⁶)',16,700)
    for i in range(5):
        x=455+105*i
        out.append(f'<path d="M{x} 165 V402" stroke="#ced9d5"/>')
        text(x,160,str(20*i),13,400,'#405955','middle')
    for j,(prefix,gate,title,desc) in enumerate([
        ('10','fixed','10 s prefix','10 s coverage'),
        ('0','fixed','Continuous prefix','10 s coverage'),
        ('0','matched','Continuous prefix','Continuous coverage')]):
        top=174+80*j
        a,b=[values['0',prefix,gate,m] for m in ('reference','neural')]
        assert a[0]==b[0]
        text(30,top+23,title,17,700)
        text(30,top+46,desc,15,400,'#405955')
        text(321,top+34,f'{a[0]:.6f}',18,700,align='middle')
        for i,row in enumerate([a,b]):
            width=row[2]*D('5.25')
            assert width<=420
            y=top+5+24*i
            out.append(f'<rect id="bar-{j}-{i}" x="455" y="{y}" width="{width:.5f}" height="16" fill="{colors[i]}"/>')
            text(round(463+width),y+14,f'{row[2]:.2f}',15,700,colors[i])
        out.append(f'<path d="M30 {top+65} H930" stroke="#ced9d5"/>')
    text(30,439,'The neural target evaluates the same material function as the forecast.',16,700)
    text(30,462,'Each row uses identical predicted frost and coverage in both bars. The scoring target alone changes.',15)
    return '\n'.join(out+['</g>','</svg>'])

if __name__=='__main__':
    assert __debug__
    print(plot((HERE/'reader-bridge.txt').read_text().splitlines()))
