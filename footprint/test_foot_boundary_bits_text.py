"""Trace the displayed counts back to both numerical archives."""
from pathlib import Path
from decimal import Decimal

root=Path(__file__).resolve().parent
def read(name):
    return (root/name).read_text()

def rows(name):
    return {int(r[0]):r for r in map(str.split,read(name).splitlines()[1:])}

def tables(text):
    return [s for s in text.splitlines() if s.startswith('| ') and s[2].isdigit()]

def table(cells):
    return '| '+' | '.join(cells)+' |'

assert __debug__
bits=rows('foot-boundary-bits.txt')
doc=read('BoundaryBits.md')
assert tables(doc)==[table([str(b),r[4],r[6],r[7],r[10]]) for b,r in bits.items() if b in (4,5,6,7,8,10,12,16)]
n=int(bits[8][6])+int(bits[8][7])
assert f'**{n} of 201**' in doc
assert f'rose for {bits[5][2]} phases and tied for {bits[5][3]}' in doc
assert all(int(r[1])==0 for b,r in bits.items() if b>=5) and int(bits[4][1])>0
assert all(int(r[4])==201 for b,r in bits.items() if b>=7) and int(bits[6][4])<201
assert all(int(r[6])+int(r[7])>0 for r in bits.values())
assert all(int(r[-1])==0 for r in bits.values())
offset=rows('foot-boundary-offset.txt')
other=read('BoundaryOffset.md')
assert tables(other)==[table([str(b),r[5],r[1],r[3],f'{Decimal(r[6]):.2f}',r[7],r[8]]) for b,r in offset.items()]
assert f"as few as {offset[5][1]} or as many as {offset[5][3]}" in other
assert f"only {offset[8][8]} phases" in other
assert all(r[5]==bits[b][4] for b,r in offset.items())
assert all(int(r[8])<201 for r in offset.values())
paper=read('../article/ShortPaper.md')
assert f'in {n} of 201 phases' in paper and '](../footprint/BoundaryBits.md)' in paper
