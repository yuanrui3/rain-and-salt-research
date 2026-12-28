"""Identify which denominator and pairing each roughness score uses."""
from contextlib import redirect_stdout
from io import StringIO
from math import sqrt
from reader_coarse import HERE,main,metrics

assert __debug__
def check(rows,early,late,drift):
    a,d=metrics(rows)
    assert a==[early,late] and d==drift

check([(1,1,1,1)],(1,0),(1,0),0)
check([(1,-1,1,-1)],(1,2),(1,2),0)
check([(1,-1,-1,1)],(1,2),(1,2),4)
check([(1,0,0,0),(-1,0,0,0)],(.5,1),(0,0),1)
check([(1,0,0,0),(0,0,0,0)],(.25,.5),(0,0),sqrt(.5))
with redirect_stdout(StringIO()) as s:
    main()
assert s.getvalue()==(HERE/'reader-coarse.txt').read_text()
