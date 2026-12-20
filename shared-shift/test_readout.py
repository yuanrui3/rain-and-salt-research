"""Invented cell counts. No fits or weather fields involved."""
from readout import DEPTHS, readout


def counts(row):
    assert sum(row.values()) == 4
    return {d: {k:n*4**d for k,n in row.items()} for d in DEPTHS}


def run():
    row = {'--++':1, '--??':1, '0?--':1, '++++':1}
    a = counts(row)
    lines = readout(a).splitlines()[1:]
    assert len(lines) == 64
    for line in lines:
        d, name, code, lo, hi, total, tied, unknown, decision = line.split()
        unit = 4**int(d)
        assert int(total) == 4*unit
        def cell(value):
            n,r = divmod(int(value), unit)
            assert r == 0
            return n
        found = tuple(map(cell, (lo,hi,tied,unknown)))+(decision,)
        if name == 'both_times':
            assert found[2:4] == (1,1)
            assert found[:2] == (int(code in ('--++','++++')),
                                 int(code in ('--++','++++'))+int(code.startswith('--')))
        if (name,code) == ('both_times','----'):
            assert found == (0,1,1,1,'unresolved')
        if (name,code) == ('both_8s','--'):
            assert found == (2,2,1,0,'present')
        if (name,code) == ('rough_12s','+'):
            assert found == (2,3,0,1,'present')
        if (name,code) == ('both_times','+-+-'):
            assert found == (0,0,1,1,'absent')
    for faulty in ({8:a[8]}, counts({'????':3,'000':1}),
                   {8:a[8],12:{'++++':4**13}}, counts({'xxx?':4})):
        try:
            readout(faulty)
        except (ValueError, ArithmeticError):
            pass
        else:
            raise AssertionError('bad records accepted')
    print('PASS joint, single-time and marginal counts, refinement and fault cases')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    run()
