"""First-event timeline built from the published observation tables."""
from pathlib import Path

tables = []
for line in Path(__file__).with_name('RestartResults.md').read_text().splitlines():
    if line.startswith('| History | First ice'):
        tables.append({})
    elif tables and len(tables[-1])<3 and line.startswith(('| Mild then strong |','| Strong then mild |','| Reset |')):
        cells = [x.strip() for x in line.split('|')[1:-1]]
        if len(cells)==7:
            tables[-1][cells[0]] = tuple(map(int,cells[1:4]))
assert len(tables)==2 and len(tables[0])==len(tables[1])==3
for name,(ice,byte,mask) in tables[0].items():
    assert tables[1][name][1:]==(byte,mask)
    assert 0<=ice<byte<mask<4800

assert [v[1] for v in tables[0].values()]==[3780,3060,190]
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 346" role="img">')
print('<title>Same saved appearance, different coverage onset</title>')
print('<desc>Both solvers first detect a nonzero coverage byte after 63 or 51 minutes. Discarding heat gives 3 minutes 10 seconds.</desc>')
print('<rect width="860" height="346" fill="#f9faf7"/>')
print('<g font-family="sans-serif" fill="#172f37" font-size="15">')
print('<text x="24" y="33" font-size="22" font-weight="bold">Same saved appearance, different coverage onset</text>')
print('<text x="24" y="59">Minutes of common cooling after the save · sampled every ten seconds</text>')
for m in range(0,81,10):
    x = 190+8*m
    print(f'<path d="M{x} 94v166" stroke="#d7ded9"/>')
    print(f'<text x="{x}" y="87" text-anchor="middle">{m}</text>')
for i,name in enumerate(('Mild then strong','Strong then mild','Reset')):
    _,byte,mask = tables[0][name]
    x,end = (190+t/7.5 for t in (byte,mask))
    y = 119+57*i
    print(f'<text x="24" y="{y+5}">{name}</text>')
    print(f'<path d="M190 {y}H830" stroke="#c3cfc9" stroke-width="2"/>')
    print(f'<path d="M{x:.2f} {y}H{end:.2f}" stroke="#509e9b" stroke-width="3"/>')
    print(f'<circle cx="{x:.2f}" cy="{y}" r="6" fill="#006c69"/>')
    print(f'<rect x="{end-5:.2f}" y="{y-5}" width="10" height="10" fill="#9c481e"/>')
    print(f'<text x="{x:.2f}" y="{y+23}" text-anchor="middle">{byte//60}:{byte%60:02d}</text>')
print('<circle cx="31" cy="290" r="6" fill="#006c69"/><text x="46" y="295">First nonzero coverage byte (min:sec)</text>')
print('<rect x="402" y="285" width="10" height="10" fill="#9c481e"/><text x="424" y="295">First positive coverage mask</text>')
print('<text x="24" y="326">Both solvers agree on these two sampled events. Reset discards the heat stored during the warm hours.</text>')
print('</g></svg>')
