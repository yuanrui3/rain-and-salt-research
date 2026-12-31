"""Compare regenerated pilot metrics and the prefix finding with the article."""
from contextlib import redirect_stdout
from decimal import Decimal as D
from io import StringIO
from pathlib import Path
import re


def compare(actual, displayed, original):
    x,y = D(actual),D(displayed)
    assert x.is_finite() and y.is_finite() and min(x,y)>=0
    if original:
        assert actual==displayed,(actual,displayed)
    else:
        assert abs(x-y)<=max(D('5e-9'),D('5e-8')*max(x,y)),(x,y)


def check(article, pilot, prefix, residual, *, original=False):
    assert __debug__
    rows = [tuple(s.strip() for s in line.split('|')[1:-1])
            for line in article.splitlines() if line.startswith('| ')]
    assert len(rows)==24 and rows[0][:2]==('Group','Method')
    assert rows[12][:3]==('Method','Target','Cells/h')
    table = iter(rows[2:12])
    lines = iter(pilot.splitlines())
    assert next(lines).startswith('Terminal worst-case lower bounds')
    for name in ('ordinary','aliased'):
        assert next(lines).split()==[name,'method','soil_MAE','groundwater_MAE','release_MAE',
                                    'peak_mass_defect','invalid_hours']
        values={}
        for method in ('persistence','Euler','PINN','operator','sensor-exact'):
            source = next(lines).split()
            row = next(table)
            assert row[:2]==(name.capitalize(),method) and source[0]==method
            assert len(source)==6 and len(row)==7 and row[-1]==source[-1]=='0'
            for x,y in zip(source[1:5],row[2:6]):
                compare(x,y,original)
            values[method]=tuple(map(D,source[1:5]))
            if name=='ordinary' and method=='operator':
                assert next(lines)=='ordinary screen True'
        op=values['operator']
        if name=='ordinary':
            assert all(x<y for x,y in zip(op[:3],values['Euler'][:3])) and op[3]<=D('.01')
            assert all(x<y for x,y in zip(values['sensor-exact'][:3],op[:3]))
        else:
            assert op[3]>=D('1.499999999') and op[0]>values['Euler'][0]
    assert list(lines)==['PASS reference, derivative, initial state and sensor controls']
    p=prefix.splitlines()
    assert len(p)==4 and p[-1]=='prefix response exceeds tolerance True'
    sep=D(p[0].split()[-1])
    shift=D(p[1].split()[-1])
    errors=list(map(D,p[2].split()[-3:]))
    assert shift < -D('1e-7') and all(e>=0 for e in errors)
    prose=next(line for line in article.splitlines() if line.startswith('The [prefix check]'))
    decimals=re.findall(r'−?0\.\d+',prose)
    assert len(decimals)==6 and D(decimals[2])==D('1e-7')
    for v,t in zip([sep,shift,*errors],decimals[:2]+decimals[3:]):
        target=D(t.replace('−','-'))
        slack=D(0) if original else D('5e-9')
        assert abs(v-target)<=D(5).scaleb(target.as_tuple().exponent-1)+slack
    data=residual.splitlines()
    assert len(data)==12 and data[-1]=='PASS signed hourly residual checks, numerical diagnostic only'
    keys=set()
    for line,row in zip(data[1:-1],rows[14:]):
        fields=line.split()
        assert len(fields)==len(row)==6 and tuple(fields[:3])==row[:3]
        keys.add(row[:3])
        for x,y in zip(fields[3:],row[3:]):
            compare(x,y,original)
    assert keys=={(method,group,n) for n in ('32','128') for method in ('PINN','operator')
                  for group in ('ordinary','aliased','reconstructed')
                  if method=='operator' or group!='reconstructed'}


def capture(fn):
    buf=StringIO()
    with redirect_stdout(buf):
        fn()
    return buf.getvalue()


if __name__=='__main__':
    assert __debug__
    import hydro, prefix, residual_audit
    check(Path(__file__).with_name('Results.md').read_text(),capture(hydro.evaluate),
          capture(prefix.check),capture(residual_audit.main))
    print('PASS both pilot tables, ordinary screen and negative prefix finding')
