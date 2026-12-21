"""Reject altered archive rows using only invented input arrays."""
from test_visit_score import maps
from visit_verify import verify
from visit_score import evaluate


def validate(lines,inputs):
    rows = iter(lines)
    verify('analytic',inputs,rows)
    assert next(rows,None) is None


def run():
    inputs = maps()
    source = list(evaluate('analytic',inputs))
    validate(source,inputs)
    for prefix,i,new in [('bytes',4,'239'),('terminal',6,'10'),('view',5,'0.8'),
                         ('view',9,'1'),('drift',6,'nan'),('primary',1,'fail'),
                         ('half',7,'5/2'),('half',8,'1'),('half',9,'-3')]:
        changed = source.copy()
        j = next(j for j,s in enumerate(changed) if s.startswith(prefix+' '))
        row = changed[j].split()
        assert row[i]!=new
        row[i] = new
        changed[j] = ' '.join(row)
        try:
            validate(changed,inputs)
        except AssertionError:
            continue
        raise AssertionError(f'accepted {prefix} column {i}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS synthetic archive and nine altered fields')
