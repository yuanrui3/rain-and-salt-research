"""Draw the three angular measurements on one common scale."""
from pathlib import Path
from xml.sax.saxutils import escape

rows = [r.split() for r in Path(__file__).with_name('results.txt').read_text().splitlines()[4:8]]
assert [r[0] for r in rows]==['Attached','Smooth','Sliding','Frozen']
print('<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="410" viewBox="0 0 1100 410">')
print('<title>Where does the shading normal move?</title>')
print('<desc>Frozen has zero drift in camera coordinates and the most in object coordinates. '
      'Smooth has zero drift on the object but nonzero endpoint error.</desc>')
print('<rect width="1100" height="410" rx="12" fill="#f5f8f6"/>')
print('<g font-family="Arial, sans-serif" fill="#173b40">')


def label(x,y,words,size=18,weight='normal'):
    print(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{escape(words)}</text>')


label(30,43,'A normal fixed to the camera can drift on the surface',27,'bold')
label(30,77,'Synthetic turntable · 20 adjacent view pairs · 1,008 shared anchor observations · Common scale 0–18°')
for i,heading in enumerate(('Camera-frame drift','Object-frame drift','Endpoint error')):
    label(193+298*i,127,heading,20,'bold')
for j,row in enumerate(rows):
    y = 150+48*j
    label(30,y+20,row[0],19,'bold')
    for i,(raw,color) in enumerate(zip(row[1:4],('#527894','#a64a27','#11736a'),strict=True)):
        value = float(raw)
        assert 0 <= value <= 18.
        x = 193+298*i
        print(f'<rect x="{x}" y="{y}" width="186" height="24" rx="3" fill="#dfe8e6"/>')
        print(f'<rect x="{x}" y="{y}" width="{186*value/18:.3f}" height="24" rx="3" fill="{color}"/>')
        label(x+197,y+19,f'{value:.2f}°',18,'bold')
label(30,364,'Drift compares two views of the same surface point. Endpoint error compares each view with its reference.',17)
label(30,389,'The frozen control copies the first shading normal of each pair. The smooth control removes its surface detail.',17)
print('</g></svg>')
