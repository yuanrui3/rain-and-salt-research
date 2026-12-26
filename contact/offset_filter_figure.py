"""Render the primary neural rows on a common RMS scale."""
from pathlib import Path
from decimal import Decimal as D

rows = {}
for line in Path(__file__).with_name('OffsetFilterResults.md').read_text().splitlines():
    if line.startswith('## Independent'):
        break
    if '| neural |' in line and line.count('|')==10:
        order,_,fmt,signal,total,*rest = (s.strip() for s in line.split('|')[1:-1])
        if fmt in ('U','X','S'):
            rows[order,fmt] = D(signal)*1000000,D(total)*1000000
assert len(rows)==6
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 402" role="img">')
print('<title>Diffuse contrast error after bilinear filtering</title>')
print('<desc>For both neural event orders, restricting the range reduces error more than changing the coordinates.</desc>')
print('<rect width="840" height="402" fill="#fbfaf5"/>')
print('<g font-family="sans-serif" font-size="15" fill="#192f37">')
print('<text x="24" y="32" font-size="21" font-weight="bold">Diffuse contrast error at two bytes per direction</text>')
print('<text x="24" y="58">Neural material · RMS × 1,000,000 · lower is better · dashed line marks the signal</text>')
formats = [('U','Full-range components','#7b858e'),('X','Bounded components','#347389'),('S','Bounded slopes','#146545')]
for i,order in enumerate(('stamp first','wash first')):
    top = 90+i*147
    signal = rows[order,'S'][0]
    x = 218+signal*D('.74')
    print(f'<text x="24" y="{top}" font-weight="bold">{order.capitalize()}</text>')
    print(f'<text x="{x:.1f}" y="{top}" text-anchor="middle">Signal {signal:.1f}</text>')
    for j,(fmt,label,color) in enumerate(formats):
        y = top+13+j*32
        ref,value = rows[order,fmt]
        assert signal==ref and 0<=value<=800
        width = value*D('.74')
        print(f'<text x="24" y="{y+15}">{label}</text>')
        print(f'<rect x="218" y="{y}" width="{width:.1f}" height="19" fill="{color}"/>')
        print(f'<text x="{223+width:.1f}" y="{y+15}">{value:.1f}</text>')
    print(f'<path d="M{x:.1f} {top+6}v96" stroke="#4d241a" stroke-width="2" stroke-dasharray="4 3"/>')
print('<text x="24" y="382">768 synthetic samples per order. The signal measures a change in stamp contrast.</text>')
print('</g></svg>')
