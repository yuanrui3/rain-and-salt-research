"""Plot the two exact material risks and the one-sided nightly constraint."""
from decimal import Decimal as D, ROUND_FLOOR
from pathlib import Path
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent


def material(path):
    rows = [line.split() for line in path.read_text().splitlines()
            if line.startswith('family material ')]
    assert [r[2] for r in rows] == ['1','4','512']
    return rows


def chart():
    sampling = material(HERE.parent/'sampling'/'results.txt')
    risk = [D(r[8])/D(r[9]) for r in sampling[:2]]
    assert sampling[2][8:]==['-','-']
    bound = D(material(HERE/'results.txt')[2][8])
    risk.append(bound)
    pct = [f'{p*100:.2f}%' for p in risk[:2]]
    pct.append('≥ '+str((bound*100).quantize(D('.01'),rounding=ROUND_FLOOR))+'%')
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="362" viewBox="0 0 940 362" role="img" aria-labelledby="title desc">',
             '<title id="title">Probability of at least one material ranking reversal</title>',
             f'<desc id="desc">Global {pct[0]}. Per fold {pct[1]}. Nightly {pct[2]}, upper end unknown.</desc>',
             '<rect width="940" height="362" fill="#f6f8fa" rx="12"/>',
             '<g font-family="Arial, sans-serif" fill="#162938">']
    def label(x,y,size,s,attr=''):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" {attr}>{s}</text>')
    label(26,38,24,'Chance of reversing at least one material ranking','font-weight="bold"')
    label(26,67,17,'12 table versus network comparisons on 512 synthetic nights')
    for j in range(5):
        x = 238+137*j
        parts.append(f'<path d="M{x} 96V273" stroke="#c8d2da"/>')
        label(x,295,15,f'{j*25}%','text-anchor="middle"')
    for j,name in enumerate(['One study draw','One draw per fold','One draw per night']):
        y = 119+j*63
        label(26,y+6,18,name)
        label(912,y+6,19,pct[j],'text-anchor="end" font-weight="bold"')
        x = f'{238+548*risk[j]:.2f}'
        if j<2:
            parts.append(f'<circle cx="{x}" cy="{y}" r="8" fill="#006959"/>')
        else:
            parts.append(f'<path d="M{x} {y}H786" stroke="#a45014" stroke-width="4" stroke-dasharray="7 5"/>')
            parts.append(f'<path d="M{x} {y-10}v20" stroke="#a45014" stroke-width="5"/>')
            label(553,y-12,15,'Lower bound only','fill="#873d0e" text-anchor="middle"')
    label(26,336,16,'Dots show exact probabilities. The dashed line shows the range left open by the bound.')
    parts.extend(['</g>','</svg>'])
    svg = '\n'.join(parts)
    ET.fromstring(svg)
    return svg


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(chart())
