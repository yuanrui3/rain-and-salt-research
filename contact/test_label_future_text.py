"""Tie the main horizon claims to the registered records."""
from pathlib import Path
folder = Path(__file__).resolve().parent
paper = (folder.parent/'article/SkipRecords.md').read_text()
note = (folder/'LabelFuture.md').read_text()
rows = [line.split() for line in (folder/'label-future.txt').read_text().splitlines()]
assert len(rows)==12 and all(r[15:]==['0','-','-','-'] for r in rows)
joint = [r for r in rows if r[2]=='joint']
normal = [r for r in rows if r[2]=='normal']
assert len(joint)==len(normal)==4
assert all(r[3:6]==['0','1','1'] and r[6]=='2' and r[10:13]==['1']*3 for r in joint)
total = len(joint)*221
early = sum(int(r[14]) for r in joint)
assert sum(int(r[3]) for r in normal)==2
assert {float(r[11]) for r in normal}=={23,24}
depth, = [line.split() for line in (folder/'marked-sequence.txt').read_text().splitlines()
          if line.split()[:2]==['255','64']]
for text in (paper,note):
    assert f'{int(depth[2]):,} bits' in text and str(total) in text and str(early) in text
