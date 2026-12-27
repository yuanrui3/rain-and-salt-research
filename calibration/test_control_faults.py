"""Check each outcome against the declared control schema."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import permutations
from pathlib import Path
from math import inf,nan
import calibrate as c
import test_calibrate as original
import control_faults as audit


def check():
    buf = StringIO()
    root = Path(__file__).resolve().parent
    with redirect_stdout(buf):
        original.run()
    assert buf.getvalue()==Path(original.__file__).with_name('results.txt').read_text()
    assert audit.strict(*original.fixture())==c.calibrate(*original.fixture())
    signed = {'z','rough','light','state'}
    unsigned = {'pixel','normal'}
    rows = audit.audit(c.calibrate)
    strict = audit.audit(audit.strict)
    article = (root/'ControlFaults.md').read_text().splitlines()
    for label,keys in [('signed',signed),('unsigned',unsigned)]:
        names = ['null','positive']+(['negative'] if label=='signed' else [])
        repeats = len(names)*(len(names)-1)*3
        count = repeats*len(keys)
        for variant in ('missing','invalid','same','separate'):
            hidden = variant in ('missing','same')
            raw = rows[label,variant]
            values = [raw[k] for k in ('total','rejected','verified','missing','joint')]
            assert values==[count,0,0,count,repeats] if hidden else values==[count,count,0,0,0]
            assert article.count(f'| {label} | {variant} | '+' | '.join(map(str,values))+' |')==1
            trial = strict[label,variant]
            if variant=='missing':
                assert trial==raw
            else:
                assert trial['rejected']==trial['total']==count and not trial['joint']
        for key in keys:
            for m,b in permutations(names,2):
                for value in (nan,-inf,inf):
                    for missing,invalid in ((True,None),(False,2),(True,2),(True,0)):
                        args = original.fixture()
                        if missing:
                            args[3][2]['observations'][key][m] = None
                        if invalid is not None:
                            args[3][invalid]['observations'][key][b] = value
                        for fn in (c.calibrate,audit.strict):
                            reject = invalid is not None and (fn is audit.strict or not missing or invalid!=2)
                            try:
                                result = fn(*args)
                            except ValueError:
                                assert reject
                                continue
                            assert not reject
                            assert result==fn(*args[:2],args[2][::-1],args[3][::-1])
                            assert result==c.calibrate(*args)
                            assert [(k,s) for k,_,s in result.values if s!='verified']==[(key,'missing')]
                            outcome = c.eligible(result,original.example())
                            assert outcome['joint']==(key in ('normal','rough'))
                            assert outcome[key]=='unavailable'
    audit.report(c.calibrate)
    audit.report(audit.strict)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
