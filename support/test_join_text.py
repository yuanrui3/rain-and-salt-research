"""Cross-check the public count table, witness, and main manuscript."""
from pathlib import Path
import re

if not __debug__:
    raise SystemExit("Enable assertions")
folder = Path(__file__).resolve().parent
rows = (folder/'join-bounds.txt').read_text().splitlines()[3:]
doc = (folder/'JoinBounds.md').read_text()
table = [line for line in doc.splitlines() if re.match(r'^\| (Thickness|Roughness|Normal distance) \|',line)]
assert len(rows)==len(table)==12
channels = dict(mm='Thickness',roughness='Roughness',normal='Normal distance')
labels = {'identity':'Same site','step':'One step or stay','step+mm':'Also match thickness contrast','free':'Anywhere'}
for line,actual in zip(rows,table,strict=True):
    k,r,u,v,w,z = line.split()
    assert actual==f'| {channels[k]} | {labels[r]} | {u}–{v} | {w}–{z} |'
proof = (folder/'join-witness.txt').read_text().splitlines()
assert proof[3]=='roughness 21 20 69' and len(proof[6:])==38
assert 'roughness step+mm 0 21 20 41' in rows
paper = (folder.parent/'PAPER.md').read_text()
for text in (doc,paper):
    assert '21 increases and 20 decreases' in text
    assert '38 late observations' in text and '−0.001981' in text
assert paper.count('(support/JoinBounds.md)')==1
assert 'seven two-site swaps, two four-site cycles, one six-site cycle and one ten-site cycle' in doc
print('PASS twelve bounds rows and paired manuscript counts')
