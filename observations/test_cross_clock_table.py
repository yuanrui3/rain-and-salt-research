"""Corrupt one record at a time in an invented numerical report."""
import numpy as np
from cross_clock_core import results
from cross_clock_report import lines
from cross_clock_table import validate


def main():
    rng = np.random.default_rng(173)
    target = rng.uniform(.05,.65,(3,16,4))
    output = {}
    for mode in ('byte','raw'):
        bank = {name:rng.random((5,3,4,16,4)) for name in ('coarse','main','both','scaled')}
        output[mode] = results(bank,target)
    table = list(lines(output))
    records = validate(table)
    assert any(f=='yes' for s,f in records.values())
    def reject(rows):
        try:
            validate(rows)
        except AssertionError:
            return
        raise AssertionError('corrupted report accepted')
    reject(table[:-1])
    reject(table[:2]+[table[1]]+table[3:])
    reject(table[:-1]+[table[-2]])
    for pos,index,replace in [(1,3,'-0.1'),(1,5,'0.01'),(50,4,'1.5'),(50,5,'tie'),
                              (50,6,'yes'),(49,0,'unit'),(1,4,'NaN')]:
        row = table[pos].split()
        assert row[index]!=replace
        row[index] = replace
        reject(table[:pos]+[' '.join(row)]+table[pos+1:])
    print('PASS decimal table, fixed-clock signs, norm bounds and ten fault injections')


if __name__=='__main__':
    main()
