"""Check simultaneous missing and nonfinite controls on the published fixture."""
from collections import Counter
from itertools import permutations
import math
import calibrate as c
from test_calibrate import fixture,example


def strict(setting,spec,fit,verify):
    # Validate present fields before the original channel-level missingness check.
    for group in verify:
        for key,record in group['observations'].items():
            if record is None:
                continue
            names = ('null','positive','negative') if key in c.SIGNED else ('null','positive')
            c.matches(record,names)
            for field,value in record.items():
                if value is not None:
                    c.scalar(value)
                    if field=='null' and value<0:
                        raise ValueError('negative magnitude')
    return c.calibrate(setting,spec,fit,verify)


def cases():
    for key in c.UNITS:
        fields = fixture()[3][-1]['observations'][key]
        for missing,invalid in permutations(fields,2):
            for value in (math.nan,math.inf,-math.inf):
                for variant in ('missing','invalid','separate','same'):
                    args = fixture()
                    groups = args[-1]
                    if variant!='invalid':
                        groups[-1]['observations'][key][missing] = None
                    if variant!='missing':
                        groups[0 if variant=='separate' else -1]['observations'][key][invalid] = value
                    yield key,variant,args


def measure(function,args,key):
    try:
        cal = function(*args)
    except ValueError:
        return 'rejected',False
    status = {k:s for k,_,s in cal.values}
    assert all(s=='verified' for k,s in status.items() if k!=key)
    return status[key],c.eligible(cal,example())['joint']


def audit(function):
    counts = {}
    for key,variant,args in cases():
        result = measure(function,args,key)
        reverse = args[:2]+[v[::-1] for v in args[2:]]
        assert result==measure(function,reverse,key)
        group = 'signed' if key in c.SIGNED else 'unsigned'
        row = counts.setdefault((group,variant),Counter())
        row['total'] += 1
        row[result[0]] += 1
        row['joint'] += int(result[1])
    return counts


def report(function):
    for (group,variant),row in audit(function).items():
        print(group,variant,*(row[k] for k in ('total','rejected','verified','missing','joint')))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report(c.calibrate)
    report(strict)
