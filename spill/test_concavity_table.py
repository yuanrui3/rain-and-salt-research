"""Check the reporting path entirely on constructed records."""
from fractions import Fraction as F
from concavity_table import HEADER, read, table
from concavity_score import compare


def checks():
    baseline = '\n'.join(key+' byte decreasing_slope 3 3 positive positive positive'
                         for key in ('all','omit30'))
    baseline += '\nall byte decreasing_slope min 0.01\nomit30 byte decreasing_slope max 0.1'
    m = [F(1)]*4
    small = [([F(0),F(1,5),F(2,5),F(1)],m)]
    large = [([F(0),F(0),F(0),F(1)],m)]
    rows = compare([(small,large)]*2)
    records = [str(n)+row[1:] for n in (164,163) for row in rows]
    def decode(items):
        return read('\n'.join([HEADER]+items),baseline)
    assert len(table(decode(records)).splitlines()) == 6
    def example(method,l,u,a,b):
        label = 'positive' if method == 'scaled' else method
        end = '2 0.01' if method == 'scaled' else '- -'
        template = f'4 {l} 0 3 0 255 {u} 0 3 0 255 1/2 {a} {b} {label} {method} {end}'
        return [f'{n} {i} {template}' for n in (164,163) for i in (0,1)]
    for method in ('scaled','unresolved'):
        decode(example(method,'-0.1','0.03','0.1','0.2'))
    decode(example('negative','-0.1','-0.03','0.2','0.1'))
    decode(example('zero-witness','-0.1','0','0.2','0.2'))
    count = 0
    for pos,wrong in [(0,'163'),(1,'1'),(2,'5'),(3,'-1'),(4,'7'),(6,'260'),
                      (8,'10'),(13,'2'),(14,'0.999'),(16,'negative'),(18,'5')]:
        bad = records[0].split()
        bad[pos] = wrong
        try:
            decode([' '.join(bad)]+records[1:])
        except AssertionError:
            count += 1
        else:
            raise AssertionError((pos,wrong))
    print('PASS table, five outcomes and',count,'rejected edits')


if __name__ == '__main__':
    checks()
