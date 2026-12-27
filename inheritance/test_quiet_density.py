"""Independent prefix bounds from integer dynamic programming."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import quiet_density as a
from test_quiet_spacing import brute


def check():
    brute()  # Independent exhaustive check of the masks used below.
    masks = a.histories()
    longest = []
    for m in range(336):
        longest.append(1+max((longest[n] for n in range(m) if 2*3**m>4**n),default=0))
        assert len(a.greedy(m+1))==max(longest)
    for size in a.PREFIX:
        steps = a.greedy(size)
        assert steps[0]==0 and steps[-1]<size
        for n,m in zip(steps,steps[1:]+[a.earliest(steps[-1])]):
            assert m>n and 2*3**m>4**n
            assert m==n+1 or 2*3**(m-1)<=4**n
        assert a.earliest(steps[-1])>=size
    for word in masks:
        hits = [n for n in range(18) if word&(1<<n)]
        for i,m in enumerate(hits):
            assert all(2*3**m>4**n for n in hits[:i])
    actual = [max(sum((w>>j)&1 for j in range(n)) for w in masks) for n in range(1,19)]
    assert actual==[1,2,3,4,5,6,7,8,8,9,9,9,9,9,10,10,10,10]
    assert all(x<=y for x,y in zip(actual,longest))
    assert [len(a.greedy(n)) for n in a.PREFIX]==[11,16,24,41]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
    buf = StringIO()
    with redirect_stdout(buf):
        a.report()
    print(buf.getvalue(),end='')
    assert buf.getvalue() in Path(__file__).with_name('QuietDensity.md').read_text()
