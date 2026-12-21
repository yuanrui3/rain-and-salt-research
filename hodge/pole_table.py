"""Extract the primary cell and all shared eight-second views after audit."""
from pathlib import Path
from math import isfinite,fsum

HERE = Path(__file__).resolve().parent
MODES = ('Independent','Commit','Preview','Clear')
GROUPS = ('neither','omission','stamp','both')
MATERIALS = ('analytic','table','neural')
CLOCKS = {'Early':(2,3,8,14),'Late':(2,7,8,14)}


def parse(lines):
    cells,parts,sizes = {},{},{}
    status = None
    for line in lines:
        tokens = line.split()
        if tokens[0]=='primary':
            assert status is None and len(tokens)==2
            status = tokens[1]
            continue
        category,m,mode,name,*rest = tokens
        assert m in MATERIALS and mode in MODES and name in CLOCKS
        if category=='bytes':
            key = (m,mode,name)
            assert key not in sizes
            sizes[key] = list(map(int,rest))
            charge = 718 if mode=='Clear' else 956
            assert sizes[key]==[charge,charge+112]*2
            continue
        t = int(rest[0])
        assert t in CLOCKS[name]
        key = m,mode,name,t
        if category=='cell':
            assert key not in cells and len(rest)==8
            values = tuple(map(float,rest[1:5]))
            assert all(isfinite(v) and v>=0 for v in values)
            eligible,count,first = map(int,rest[5:])
            assert 0<=count<=eligible<=221
            assert 0<=first<221 if count else first==-1
            cells[key] = (*values,eligible,count,first)
        else:
            assert category=='part' and len(rest)==8 and rest[1] in GROUPS
            pk = (*key,rest[1])
            assert pk not in parts
            n,better,equal,worse,rev = map(int,rest[2:7])
            assert n==better+equal+worse and min(better,equal,worse,rev)>=0 and rev<=worse
            assert not rev or rest[1] in ('omission','stamp')
            contribution = float(rest[7])
            assert isfinite(contribution) and (n or contribution==0)
            parts[pk] = (n,better,equal,worse,rev,contribution)
    assert (len(sizes),len(cells),len(parts))==(24,96,384)
    for key,(a,b,c,d,n,r,first) in cells.items():
        items = [parts[(*key,g)] for g in GROUPS]
        assert sum(row[0] for row in items)==221 and n==items[1][0]+items[2][0]
        assert sum(row[4] for row in items)==r
        assert abs(fsum(row[5] for row in items)-(d*d-c*c))<2e-15
        assert b<=a+1e-12
    primary = cells['analytic','Commit','Early',8]
    assert status==('reversal' if primary[5] else 'absent')
    return cells,parts


def table(cells):
    yield '| Material | Rule | Early reversals | Early raw | Early corrected | Late reversals | Late raw | Late corrected |'
    yield '|---|---|---:|---:|---:|---:|---:|---:|'
    for m in MATERIALS:
        for mode in MODES:
            row = [m,mode]
            for name in CLOCKS:
                _,_,c,d,n,r,_ = cells[m,mode,name,8]
                row.extend([f'{r}/{n}',f'{1000*c:.5g}',f'{1000*d:.5g}'])
            yield '| '+' | '.join(row)+' |'


if __name__=='__main__':
    fields,_ = parse((HERE/'pole.txt').read_text().splitlines())
    print(*table(fields),sep='\n')
