"""Offline diagnostic on the same complete 700 nm sweeps as the fixed archive."""
import argparse
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from pathlib import Path

from lattice import half_grid,search
from lattice_dual import verify_search
from validate_source import audit,half
from study import solve,check,encode,scan,DIGEST,ANGLES

HERE = Path(__file__).resolve().parent


def recheck(rows,witness):
    data,expected = encode(rows,*witness)
    assert len(data)==22
    values = half(data)
    q = [0]+values[:5]+[1]
    assert q==sorted(q)
    params = list(zip(values[5::2],values[6::2]))
    assert (q,params)==witness
    maximum = max(abs((base+gain*x)-y)/y
                  for (base,gain),r in zip(params,rows) for x,y in zip(q,r))
    assert maximum==expected
    return maximum


def evaluate(rows,grid,budget=100000):
    assert len(rows)==3 and all(len(r)==7 for r in rows)
    for t in [F(9,1000),F(1,100)]:
        ok,cert = solve(rows,t)
        candidate = check(rows,t,ok,cert)
        if ok:
            break
    assert ok
    data,original = encode(rows,*candidate)
    values = half(data)
    rounded = ([0]+values[:5]+[1],list(zip(values[5::2],values[6::2])))
    assert recheck(rows,rounded)==original
    initial,status,count,steps,answer = search(rows,F(1,100),grid,values[5::2],budget)
    back = verify_search(rows,F(1,100),values[5::2],grid,budget)
    for x,y in zip((initial,status),back[:2]):
        assert 'unknown' in (x,y) or x==y
    if status!='unknown' and back[1]!='unknown':
        assert count==back[2]
    if original<=F(1,100):
        assert back[0]!='no'
        assert initial!='no'
        if status=='unknown':
            status = 'original'
            answer = rounded
    result = '-'
    if answer is not None:
        result = recheck(rows,answer)
        assert result<=F(1,100)
    return original,initial,status,count,steps,result,*back


def run(raw):
    replay = StringIO()
    with redirect_stdout(replay):
        audit(raw)
    assert replay.getvalue()==(HERE/'scores.txt').read_text()
    grid = half_grid()
    lines = ['sample original fixed overall tuples steps error reverse_fixed reverse_overall reverse_tuples reverse_steps']
    for i,name in enumerate(DIGEST,1):
        cells = scan(name,raw[name])
        rows = [[cells[700,p,v] for p in ANGLES] for v in [45,60,70]]
        result = evaluate(rows,grid)
        assert result[0]==F(replay.getvalue().splitlines()[i].split()[5])
        lines.append('S'+str(i)+' '+' '.join(map(str,result)))
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',required=True,type=Path)
    args = parser.parse_args()
    print(run({n:(args.source/n).read_bytes() for n in DIGEST}),end='')
