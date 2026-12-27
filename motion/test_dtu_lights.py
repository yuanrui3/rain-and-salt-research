"""Direct dot transcription, independent integer minors and response witnesses."""
from itertools import combinations,permutations
from math import prod
from pathlib import Path
import dtu_lights as study


def determinant(rows):
    n = len(rows)
    return sum((-1)**sum(a>b for a,b in combinations(p,2))*
               prod(rows[i][j] for i,j in enumerate(p)) for p in permutations(range(n)))


def rank(rows):
    # Collapse identical columns, including any additional coincidences after deletion.
    columns = sorted(set(zip(*rows)))
    for n in range(min(len(rows),len(columns)),0,-1):
        for subset in combinations(columns,n):
            for ids in combinations(range(len(rows)),n):
                if determinant([[col[i] for i in ids] for col in subset]):
                    return n
    return 0


def check():
    lit = (range(1,7),range(1,11),range(1,15),range(1,17),
           range(3,17),range(7,17),range(11,17))
    rows = [tuple(int(j in group) for j in range(1,17)) for group in lit]
    assert rows==study.ROWS and rank(rows)==5
    lines = Path(__file__).with_name('DTULights.md').read_text().splitlines()
    output = list(study.evaluate())
    assert [row[0] for row in output]==list(range(1,8))
    for i,full,r,missing,kind,w in output:
        other = [j for j in range(1,8) if j!=i]
        assert rank([rows[j-1] for j in other])==r and full==5
        assert len(set(lit[i-1]).difference(*(lit[j-1] for j in other)))==missing==0
        if kind=='sum':
            plus = min(j for j,v in w.items() if v==1)
            second, = set(w)-{plus}
            assert plus in other and second in other and abs(w[second])==1
            op = '+' if w[second]>0 else '−'
            label = f'P{plus} {op} P{second}'
            for j in range(1,17):
                assert (j in lit[plus-1])+w[second]*(j in lit[second-1])==(j in lit[i-1])
        else:
            a, = [k for k,v in w.items() if v==1]
            b, = [k for k,v in w.items() if v==-1]
            assert all((a in lit[j-1])==(b in lit[j-1]) for j in other)
            assert a in lit[i-1] and b not in lit[i-1]
            bands = [1]*2+[2]*4+[3]*4+[4]*4+[5]*2
            label = f'Bands {bands[a-1]} and {bands[b-1]}'
        bits = ''.join(str(int(j in lit[i-1])) for j in (1,3,7,11,15))
        assert lines.count(f'| {i} | {bits} | {r} | 0 | {label} |')==1
        print(i,full,r,missing,kind,w)
    assert [i for i,_,_,_,k,_ in output if k=='response']==[3,5]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
