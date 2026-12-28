from pathlib import Path
root = Path(__file__).resolve().parent
lines = (root/'drift-order-fixed.txt').read_text().splitlines()
doc = (root/'DriftOrderFixed.md').read_text()
assert len(lines)==274
data = [line.split() for line in lines[1:265]]
assert all(row[4]=='0' and row[15:]==['0','0'] for row in data)
assert all(row[8:10]==['H','1'] for row in data[:8])
assert [tuple(map(int,row[13:15])) for row in data[:8]]==[
    (20,26),(6,6),(0,0),(0,0),(1,1),(0,0),(0,0),(0,0)]
assert '20 main and 26 higher-weight' in doc and 'each arm lost six' in doc
assert 'narrower 8-bit grid lost one per arm' in doc
for line in lines[-8:]:
    s,b,bad,*values = line.split()
    rows = [r for r in data[8:] if r[1:3]==[s,b]]
    assert len(rows)==32 and bad=='0'
    changes = 32-sum(int(v) for v in values[:9:4])
    cells = ['±1' if s=='1' else '±1/8',str(int(b)*2),f'{float(values[10]):.6e}',
             str(changes),values[9],*[str(sum(int(r[j]) for r in rows)) for j in [13,14]]]
    assert '| '+' | '.join(cells)+' |' in doc
assert len(lines[-7].split()[-1].split(','))==6
assert 'rose from 13 to 15' in doc and 'after inspecting' in doc
