"""Independent nuisance enumeration over bitsets of all 8192 schedules."""
from itertools import combinations
from pathlib import Path
from test_contact_read import rebuild
from contact_bias import certificates

HERE = Path(__file__).resolve().parent
CLOCK = range(13)
ALL = (1<<8192)-1
IN = [sum(1<<s for s in range(8192) if s>>t&1) for t in CLOCK]


def schedules(left,right,group,r):
    # An output bit means the two histories can yield a common observation.
    grouped = {}
    for t in CLOCK:
        for j in range(4):
            key = {'frame':t,'reset':(j,t>=6),'channel':j,'free':(t,j)}[group]
            grouped.setdefault(key,[]).append((t,left[t][j],right[t][j]))
    allowed = ALL
    bias = range(r-10,11-r)
    differences = {u-v for u in bias for v in bias}
    for items in grouped.values():
        possible = 0
        for d in differences:
            invalid = 0
            for t,x,y in items:
                if max(x+d-r,y-r)>min(x+d+r,y+r):
                    invalid |= IN[t]
            possible |= ALL^invalid
            if possible==ALL:
                break
        allowed &= possible
    return allowed


def lookup():
    labels,levels = rebuild()
    pairs = list(combinations(sorted(labels),2))
    masks = {}
    for start in (0,6):
        masks[start] = [[(sum(1<<t for t in c),','.join(map(str,c)))
                         for c in combinations(range(start,13),n)] for n in range(14-start)]
    for group in ('free','frame','channel','reset'):
        previous = {}
        for r in range(11):
            by_pair = {}
            for a,b in pairs:
                s = schedules(levels[a],levels[b],group,r)
                assert s|previous.get((a,b),0)==s
                by_pair[a,b] = s
            previous = by_pair
            for task in ('loss','case','shift'):
                different = {a+'/'+b:s for (a,b),s in by_pair.items() if labels[a][task]!=labels[b][task]}
                success = ALL
                for v in different.values():
                    success &= ALL^v
                for start,rows in masks.items():
                    missed = [k for k,v in different.items() if v>>rows[-1][0][0]&1]
                    winning = [(n,[w for i,w in row if success>>i&1]) for n,row in enumerate(rows)]
                    if missed:
                        assert not any(w for _,w in winning)
                        result = len(different),len(missed),'-',0,'-',min(missed)
                    else:
                        n,w = next((n,w) for n,w in winning if w)
                        result = len(different),0,n,len(w),w[0],'-'
                    yield (task,group,str(r),str(start)),list(map(str,result))


def check():
    old = {tuple(row[:4]):row[4:] for row in map(str.split,(HERE/'contact-read.txt').read_text().splitlines()[1:])}
    records = (HERE/'contact-bias.txt').read_text().splitlines()[1:]
    table = {tuple(row[:4]):row[4:] for row in map(str.split,records)}
    assert len(table)==len(records)==264
    for key,result in lookup():
        task,group,r,start = key
        assert table.pop(key)==result,key
        if group=='free' or r=='10':
            assert result==old[task,'levels','10',start]
    assert not table
    z = (0,)*4
    assert not certificates([(20,)*4],'free',10)
    assert certificates([(21,)*4],'free',10)==(1,)
    assert not certificates([(-6,6,0,0)],'frame',3)
    assert certificates([(-7,6,0,0)],'frame',3)==(1,)
    step = [z]*6+[(10,0,0,0)]*7
    assert not certificates(step,'reset',0)
    assert (1<<5)|(1<<6) in certificates(step,'channel',2)
    assert not certificates(step,'channel',3)


if __name__=='__main__':
    check()
