"""Check outcomes by anchor independently of the grouping in the report."""
from collections import Counter
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import material_validity as v


def verify():
    anchors = {'hidden','shared','absent','clipped','washout','physical','image','clear'}
    control = v.fixture.branch(False), v.fixture.branch(True)
    expected = v.freeze(control)
    assert not v.invalid((k,i,x) for i,a in enumerate(control) for k,x in a['signals'].items())
    seen = Counter()
    for k,side,missing,bad,base,result in v.references():
        seen[k,side,missing] += 1
        assert bad == [(k,side)]
        assert (result is None) == (not missing)
        assert [x.key for x in base[0] if x.joint] == ([] if missing and k=='shared' else ['shared'])
        if missing:
            assert result == base
            assert [x for x in result[0] if x.key!=k] == [x for x in expected[0] if x.key!=k]
        else:
            assert base == expected
    assert seen == {(k,i,d):9 for k in anchors-{'absent'} for i in range(2) for d in (False,True)}
    seen.clear()
    for t,side,missing,bad,row in v.candidates():
        k = t.key
        seen[k,side,missing] += 1
        assert bad == ([] if missing else [(k,side)])
        assert (t.route=='unobservable') == (k=='hidden')
        assert t.joint == (k=='shared')
        assert row['state_missing']==() and row['state_mae']==0
        assert row['missing']==(('shared',) if k=='shared' else ())
        assert row['complete']==(k!='shared')
        assert row['scored']==int(k!='shared')
        assert row['mae']==(None if k=='shared' else (0.,)*4)
        assert row['stale']==(None if k=='shared' else (0,0))
    assert seen == {(k,i,d):1 if d else 9 for k in anchors for i in range(2) for d in (False,True)}
    out = StringIO()
    with redirect_stdout(out):
        v.report()
    article = Path(__file__).with_name('MaterialValidity.md').read_text()
    assert out.getvalue() in article
    print(out.getvalue(),end='')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
