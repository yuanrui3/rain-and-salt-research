"""Check all material decisions and the displayed primary comparison."""
from itertools import product
from pathlib import Path
from decimal import Decimal as D

from transmit import DEPTHS,GATES,MODES,HEADER

LIMIT = D('1e-12')


def parse(text):
    rows = iter(text.splitlines())
    assert next(rows)==HEADER
    out = {}
    for depth,gate,model in product(DEPTHS,GATES,MODES):
        n,k,left,right,m,*scores,verdict = next(rows).split()
        assert (n,k,m)==(depth,gate,model)
        weights = tuple(map(D,(left,right)))
        assert min(weights)>=0 and max(weights)<=1
        if gate in ('open','closed'):
            assert weights==(int(gate=='open'),)*2
        if model==MODES[1]:
            assert weights==out[depth,gate,MODES[0]][0]
        vals = list(map(D,scores))
        assert len(vals)==6
        ok = True
        for i in (0,3):
            raw,byte,diff = vals[i:i+3]
            assert min(raw,byte)>=0 and abs(byte-raw-diff)<=D('1e-17')
            if gate=='closed':
                assert max(raw,byte)<=LIMIT
            if depth=='control':
                assert byte<=LIMIT
            ok &= byte>LIMIT and diff>LIMIT
        assert verdict==('yes' if ok else 'no')
        out[depth,gate,model] = weights,vals,verdict
    assert next(rows,None) is None
    return out


def table(data):
    for gate,model in product(GATES,MODES):
        w,vals,verdict = data['20',gate,model]
        fmt = lambda x:format(float(x),'.5g')
        yield '| '+' | '.join([gate,model,*map(fmt,w),*map(fmt,vals),verdict])+' |'


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    here = Path(__file__).resolve().parent
    out = parse((here/'transmission.txt').read_text('ascii'))
    body = (here/'Material.md').read_text('utf8')
    assert list(table(out))==[r for r in body.splitlines() if r.startswith(tuple('| '+g+' |' for g in GATES))]
    print('PASS 40 paired material comparisons, masks, controls and primary table')
