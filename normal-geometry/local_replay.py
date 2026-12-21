"""Recompute the site matrices and check a saved witness without refitting light directions."""
from local_score import HERE,matrices,difference,decimal_replay,recover_controls
from local_verify import validate
from fractions import Fraction as F


def replay(text,controls,inputs):
    result = validate(text,*controls)
    rows = iter(text.splitlines())
    for (frost,group),decision in result.items():
        assert next(rows).split()==['case',frost,group]
        ids = [i for i in range(164) if group=='all' or i!=30]
        raw = [inputs[arm,frost] for arm in ('main','both')]
        for arm in raw:
            for field in arm:
                assert field.shape==(164,4,16,3) and field.dtype.name=='float64'
        arms = [[matrices(field,ids) for field in arm] for arm in raw]
        for low,high in zip(*arms):
            for q in difference(low,high):
                assert tuple(map(F,next(rows).split()[3:]))==q
        for _ in range(2):
            fields = [[tuple(map(F,next(rows).split()[-2:])) for j in range(16)] for p in range(2)]
            selected = int(next(rows).split()[2])
            for arm in range(2):
                for k in range(2):
                    decimal_replay(raw[arm][k],ids,fields[selected],arms[arm][k])
    assert next(rows,None) is None
    return result


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    from score import observations
    inputs = {(arm,frost):(a,b) for arm,frost,a,b in observations()}
    replay((HERE/'local.txt').read_text(),recover_controls(),inputs)
    print('PASS regenerated site matrices and decimal replays of both selected fields')
