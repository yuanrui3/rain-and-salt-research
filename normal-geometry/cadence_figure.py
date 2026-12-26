"""Display the largest count over known phases for each of the first four strides."""
from pathlib import Path


def extract(text):
    data = {}
    for line in text.splitlines():
        if not line.startswith(('| Raw |','| Canonical |')):
            continue
        name,*fields = [x.strip().replace(',','') for x in line.strip('|').split('|')]
        sec,m,lo,p,hi,q,n = map(int,fields)
        assert sec==10*m and 0<lo<=hi<=100000
        assert 0<=p<m and 0<=q<m and 0<=n<=m
        assert (n==m)==(hi<=45247) and (n==0)==(lo>45247)
        assert (name,sec) not in data
        data[name,sec] = hi
    return data


def render(data):
    out = []
    add = out.append
    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 440" role="img">')
    add('<title>Record count by observation interval</title>')
    add('<desc>Maximum across known phases for raw and grouped inputs. The dashed line marks 45,247 available liquid codes.</desc>')
    add('<rect width="900" height="440" fill="#f9faf7"/>')
    add('<g font-family="sans-serif" fill="#172f37" font-size="15">')
    add('<text x="24" y="34" font-weight="bold" font-size="23">How many records preserve every scheduled observation?</text>')
    add('<text x="24" y="60">Two hours of continuous cooling · largest count across known phases · both endpoints included</text>')
    colors = ('#235769','#bc633f')
    for x,color,label in zip((24,162),colors,('Raw inputs','Grouped inputs')):
        add(f'<rect x="{x}" y="81" width="16" height="12" fill="{color}"/>')
        add(f'<text x="{x+23}" y="93">{label}</text>')
    start = 125
    def scale(n):
        return 6*n/1000
    limit = start+scale(45247)
    add(f'<text x="{limit+8:.2f}" y="93">45,247 liquid codes</text>')
    for i,sec in enumerate((10,20,30,60)):
        y = 115+67*i
        add(f'<text x="24" y="{y+31}" font-weight="bold">{sec} s</text>')
        for j,name in enumerate(('Raw','Canonical')):
            n = data[name,sec]
            w = scale(n)
            top = y+25*j
            add(f'<rect x="{start}" y="{top}" width="{w:.3f}" height="20" fill="{colors[j]}"/>')
            add(f'<text x="805" y="{top+15}" text-anchor="end">{n:,}</text>')
    add(f'<path d="M{limit:.2f},99 V370" stroke="#172f37" stroke-width="2" stroke-dasharray="4 4"/>')
    add('<text x="24" y="406">The sampling schedule changes. The underlying simulation and the cooling forecast stay fixed.</text>')
    add('</g></svg>')
    return '\n'.join(out)


if __name__=='__main__':
    print(render(extract(Path(__file__).with_name('CadenceResults.md').read_text())))
