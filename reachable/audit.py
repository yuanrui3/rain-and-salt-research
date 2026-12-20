"""Reconstruct every contrast from the printed states without the solver."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from itertools import product
from pathlib import Path

TARGET = Path(__file__).with_name('results.txt')
TIMES = ('10','2','continuous')
SPLITS = ('8','16','24')


def close(a,b):
    assert abs(a-b)<=D('1e-12')


def ramp(x):
    x = min(D(1),max(D(0),x))
    return 3*x**2-2*x**3


def packed(x):
    return int(255*x+D('0.5'))


def audit(text):
    rows = [line.split() for line in text.splitlines()]
    def read(tag,n):
        result = {}
        for row in rows:
            if row[0]!=tag or row[1] in ('prefix_seconds','input'):
                continue
            key = tuple(row[1:1+n])
            assert key not in result
            result[key] = row[1+n:]
        return result
    state = read('state',3)
    shifts = read('rime_shift',2)
    drift = read('drift',2)
    material = read('material',4)
    assert len(state)==18 and len(drift)==6 and len(material)==16 and len(shifts)==4
    for when in TIMES:
        for split,order in product(SPLITS,('WD','DW')):
            h,r,x,b = state[when,split,order] = list(map(D,state[when,split,order]))
            assert -D('1.6')<h<0 and 0<=r<=1
            close(x,D('.85')*r*ramp(-h/D('1.6')))
            assert b==packed(x)
        for split in SPLITS[1:]:
            # Take each history's schedule change before comparing histories.
            values = []
            for order in ('WD','DW'):
                base = state[when,'8',order]
                change = [v-w for v,w in zip(state[when,split,order],base)]
                close(change[0],0)
                if when=='continuous':
                    for value in change[:3]:
                        close(value,0)
                else:
                    rational,reported = shifts[when,split]
                    m = int(split)
                    target = -F(4,5)*F(23,100)**2*F((m-8)*(24-m),3600)
                    assert F(rational)==target
                    close(D(target.numerator)/D(target.denominator),D(reported))
                    close(change[1],D(reported))
                values.append(change)
            a,b = values
            calculated = [u-v for u,v in zip(a,b)]
            printed = list(map(D,drift[when,split]))
            assert len(printed)==5
            for u,v in zip(calculated,printed):
                close(u,v)
            close(printed[4]*255,calculated[3])
            close(printed[0],0)
            close(printed[1],0)
            if split=='24':
                for item in printed:
                    close(item,0)
    gates = read('gate',0)[()]
    assert len(gates)==2
    for order,value in zip(('WD','DW'),gates):
        p = -state['10','8',order][0]
        expected = ramp((D(packed(ramp(p/D('1.25'))))/255-D('.04'))/D('.90'))
        close(expected,D(value))
    for key in product(('raw','byte'),('reference','open'),('reference','neural'),SPLITS[1:]):
        signal,gate,mode,split = key
        roughness,normal = map(D,material[key])
        assert min(roughness,normal)>=0
        column = 3 if signal=='byte' else 2
        unchanged = all(state['10',split,o][column]==state['10','8',o][column] for o in ('WD','DW'))
        if unchanged:
            close(roughness,0)
            close(normal,0)


def main():
    text = TARGET.read_text(encoding='ascii')
    audit(text)
    for pattern in ('state 10 8 WD ','drift 2 16 ','rime_shift 10 16 ','gate ','material raw open neural 24 '):
        row = next(r for r in text.splitlines() if r.startswith(pattern))
        changed = row.rsplit(' ',1)[0]+' -1'
        try:
            audit(text.replace(row,changed,1))
        except AssertionError:
            continue
        raise AssertionError('accepted altered '+pattern)
    print('PASS 18 states, 6 signed changes, 16 material rows and 5 corruptions')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    with localcontext() as ctx:
        ctx.prec = 50
        main()
