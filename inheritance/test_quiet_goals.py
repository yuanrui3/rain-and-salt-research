"""Build every cut backward and replay a suffix for each challenged class."""
from bisect import bisect_left,bisect_right
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import quiet_goals as q


def cuts(s,tables):
    seen = {s//2:()}
    while True:
        yield seen
        expanded = seen.copy()
        for g,row in tables.items():
            for y,suffix in seen.items():
                x = bisect_left(row,y)
                if 0<x<=s:
                    expanded.setdefault(x,(g,)+suffix)
        if len(expanded)==len(seen):
            return
        seen = expanded


def verify(s,binary,goals,levels,bad,bits,cost):
    tables = {g:[round((3*x+g)/4) for x in range(s+1)] for g in goals}
    original = list(cuts(s,{g:tables[g] for g in (0,s)}))[-1]
    def classes(boundaries):
        a = sorted(boundaries)
        return [bisect_right(a,i) for i in range(s+1)]
    assert classes(original)==binary
    for row,boundaries in zip(levels,cuts(s,tables),strict=True):
        assert classes(boundaries)==row
    count = len(boundaries)+1
    assert 2**(bits-1)<count<=2**bits
    assert cost==2+len(goals)*count*((bits+7)//8)
    for subset,targets in zip(bad,({s//2:()},original)):
        expected = {}
        for g,table in tables.items():
            if g in (0,s):
                continue
            for k,suffix in targets.items():
                j = bisect_left(table,k)
                if not 0<j<=s or j in original:
                    continue
                a,b = j-1,j
                key = binary[a]
                witness = (a,b,g)
                expected[key] = min(witness,expected.get(key,witness))
                for h in (g,)+suffix:
                    a,b = tables[h][a],tables[h][b]
                assert a<s//2<=b
        assert expected==subset


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    result = StringIO()
    with redirect_stdout(result):
        q.report(verify)
    print(result.getvalue(),end='')
    assert result.getvalue() in Path(__file__).with_name('QuietGoals.md').read_text()
