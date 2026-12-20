"""Audit exact expected errors and the printed table without refitting."""
from fractions import Fraction as Q
from pathlib import Path

from expected import ENDPOINTS, pairings
from quadrature import FIRST


def pretty(v):
    return format(float(v),'.6e')


def verify(text,original):
    laws,bands = pairings(original)
    it = iter(text.splitlines())
    assert next(it)=='law '+' '.join(ENDPOINTS)+' all_four event_lo event_hi'
    rows,table = {},[]
    for name in (*FIRST,*laws):
        tag,*rest = next(it).split()
        assert name==tag and len(rest)==7
        vals = tuple(map(Q,rest[:4]))
        mark = ('neural' if all(v<0 for v in vals) else
                'table' if all(v>0 for v in vals) else 'neither')
        assert rest[4]==mark
        if name in bands:
            assert tuple(map(Q,rest[5:]))==bands[name]
        else:
            assert rest[5:]==['-','-']
        rows[name] = vals
        band = '–' if name not in bands else ' to '.join(map(str,bands[name]))
        table.append('| '+' | '.join([name,*map(pretty,vals),mark,band])+' |')
    assert next(it)=='endpoint fair_min fair_max fair_status radius_squared unrestricted'
    for k,label in enumerate(ENDPOINTS):
        tag,a,b,fair,squared,status = next(it).split()
        assert tag==label
        lo,hi,r2 = map(Q,(a,b,squared))
        assert (lo,hi)==tuple(sorted(rows[name][k] for name in FIRST[1:3]))
        mu = rows['independent'][k]
        assert lo+hi==2*mu
        assert rows['same_signed'][k]+rows['opposite_signed'][k]==2*rows['same_magnitude'][k]
        assert all(lo<=r[k]<=hi for name,r in rows.items() if '.fair_signs.' in name)
        assert fair==('tied' if lo==hi==0 else 'touches_zero' if lo*hi==0 else
                      'reversal' if lo*hi<0 else 'positive' if lo>0 else 'negative')
        values = [r[k] for r in rows.values()]
        assert max((v-mu)**2 for v in values)<=r2
        assert status==('reversal' if min(values)*max(values)<0 else
                        'unresolved' if r2>mu**2 else 'excluded' if mu else 'tied')
    assert next(it,None) is None
    return table


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    here = Path(__file__).resolve().parent
    original = (here/'results.txt').read_text('ascii')
    text = (here/'expected.txt').read_text('ascii')
    table = verify(text,original)
    notes = (here/'Means.md').read_text('utf8')
    assert [s for s in notes.splitlines() if s.startswith('| ') and s.count('|')==8
            and not s.startswith('| Law |')]==table
    print('PASS 52 mean differences, endpoints, witnesses, decisions and display')
