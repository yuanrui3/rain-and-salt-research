from decimal import Decimal as D,localcontext
from bisect_witness import chain

with localcontext() as ctx:
    ctx.prec = 78
    def read(h):
        return (int(h<=D('.25'))+int(h<=D('.75')),int(h<=D('.25')+D('1e-22')))
    assert list(chain(read))==[(2,1),(1,1),(1,0),(0,0)]
    assert list(chain(lambda h:(1,1)))==[(1,1)]
    for bad in [lambda h:(int(h>D('.5')),0),lambda h:(int(h<D('.5')),)*2]:
        try:
            list(chain(bad))
        except ArithmeticError:
            continue
        raise AssertionError('Undecidable or increasing change passed')
print('PASS narrow interval, constant, unordered and simultaneous changes')
