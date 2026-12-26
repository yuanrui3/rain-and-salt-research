from check_layout_report import verify
from layout_report import report,charges

for b in (16,24,32):
    for n in (2,3,4,5,7,8,9,15,16,17,31,32,33,63,64,65):
        table = [(j,j) for j in range(n-1)]+[(2**b-1,2**b-1)]
        text = report(n,b,charges(table,b))
        verify(text,n,b)
        raw = (2*n-1)*b//8
        for broken in [text.replace('0.000%','1.000%',1),
                       text.replace(f'| {raw+6} |',f'| {raw+7} |',1),
                       text.replace('Interleaved |','Columns |',1),
                       text.replace('Raw |','Bad |',1)]:
            assert broken!=text
            try:
                verify(broken,n,b)
            except AssertionError:
                continue
            raise AssertionError('Altered layout report accepted')
print('PASS 48 layout reports near powers of two and 192 altered reports')
