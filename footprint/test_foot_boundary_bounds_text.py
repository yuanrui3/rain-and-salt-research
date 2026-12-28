from pathlib import Path
root=Path(__file__).resolve().parent
read=lambda name:(root/name).read_text()
data={(int(b),int(e)):list(map(int,nums)) for b,e,*nums in map(str.split,read('foot-boundary-bounds.txt').splitlines()[1:])}
doc=read('BoundaryBounds.md')
assert __debug__ and len(data)==26
for b in (8,9,10,11,13,16):
    row=[b]+[data[b,e][j] for j in (2,5) for e in (0,1)]
    assert '| '+' | '.join(map(str,row))+' |' in doc
for e in (0,1):
    for j,want in [(0,9-e),(1,11),(2,11)]:
        assert min(b for b in range(4,17) if all(data[k,e][j]==201 for k in range(b,17)))==want
    for b in range(4,17):
        x=data[b,e]
        assert sum(x[3:])==201 and x[5]>0
assert '](BoundaryBounds.md)' in read('BoundaryBits.md')
assert '](../footprint/BoundaryBounds.md)' in read('../article/ShortPaper.md')
