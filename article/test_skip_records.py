"""Check the short time-skip paper against the exact archives."""
from pathlib import Path
root = Path(__file__).resolve().parents[1]
text = (root/'article/SkipRecords.md').read_text()


def rows(name):
    return [line.split() for line in (root/'contact'/name).read_text().splitlines()]


def one(name,key):
    r, = [r for r in rows(name) if r[:len(key)]==key]
    return r


units = one('marked-both.txt',['255'])
assert f'{int(units[1]):,} ordinary transfers' in text
single = one('marked-dose.txt',['255'])
final = one('marked-sequence.txt',['255','64'])
spaced = one('marked-visits.txt',['bits','8'])
every = one('marked-visits.txt',['bits','64'])
assert every[2:]==[final[3]]*3
widths = [int(v) for v in [*units[4:7],single[3],final[2],spaced[3],final[3]]]
table = [r for r in text.splitlines() if r.startswith('| ')][1:]
assert widths==[int(r.split('|')[-2].strip().replace(',','')) for r in table]
assert f'{widths[-1]-widths[-3]} bits' in text
joint = [r for r in rows('marked-material.txt') if r[2]=='joint' and r[3] in ('0','64')]
assert len(joint)==8 and all(int(r[5])==2 for r in joint)
assert 'median saving was two bits' in text
angle = one('marked-plateau.txt',['site','neural','251'])
assert f'{float(angle[-1]):.3f}°' in text
