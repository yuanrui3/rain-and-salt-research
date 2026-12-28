from pathlib import Path
root=Path(__file__).resolve().parent
doc=(root/'LinkageNoise.md').read_text()
rows=[r.split() for r in (root/'linkage-noise.txt').read_text().splitlines()[1:]]
joint={(r[0],r[1]):r for r in rows if r[4]=='joint'}
table=[s for s in doc.splitlines() if s.startswith('| ')][2:]
for i,s in enumerate(table):
    a,b=joint[str(i),'1'],joint[str(i),'2']
    assert s=='| '+' | '.join([a[0],a[2],a[3],a[5].title(),b[5].title()])+' |'
assert len(table)==3 and 'changes '+joint['1','2'][7]+' scalar readings' in doc
