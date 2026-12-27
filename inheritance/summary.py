"""Score four prespecified settings supplied by the caller. No generator access."""
import numpy as np
from metrics import measure, classify, PATHS
from replay_paths import collect
from trace_check import scalar_boundaries
from test_metrics import scalar

SETTINGS = ((10,3600),(2,3600),(0,3600),(10,60))
FIELDS = ('ice','rime','continuous','packed','rough','normal')
TIMES = ('early','late')


def boundaries(starts):
    fine,coarse = starts['F'],starts['C']
    for name,extract in [('ice',lambda x: np.maximum(-x[:,0],0)),
                         ('rime',lambda x: x[:,1])]:
        diff = (extract(coarse)-extract(fine)).reshape(-1,2)
        yield name, (abs(diff).mean(),abs(diff[:,0]-diff[:,1]).mean())


def numbers(xs):
    values = np.asarray(xs)
    if values.ndim!=1 or not np.isfinite(values).all():
        raise ValueError('nonfinite or nonvector summary')
    return ' '.join(f'{x:.14e}' for x in values)


def summarize(surface,update,propagate,start,events,indices):
    n = len(start)//2
    lines = [f'pairs {n}']
    primary = []
    for fine,coarse in SETTINGS:
        label = f'{fine} {coarse}'
        paths,ref,records,starts,ends,gate = collect(surface,update,start,events,fine,coarse)
        if fine == 2:
            checks = scalar_boundaries(propagate,start,events,records,indices)
            if checks != 8*len(indices):
                raise ValueError('scalar coverage')
            lines.append(f'scalar {label} {len(indices)} {checks}')
        active = (gate>0).reshape(n,2).sum(axis=1)
        counts = np.bincount(active,minlength=3)
        lines.append(f'gates {label} '+' '.join(map(str,counts)))
        for field,pair in boundaries(starts):
            lines.append(f'boundary {label} {field} '+numbers(pair))
        for field in FIELDS:
            y,r = paths[field],ref[field]
            result = measure(y,r)
            for actual,expected in zip(result,scalar(y,r),strict=True):
                np.testing.assert_allclose(actual,expected,atol=1e-11,rtol=1e-9,
                                           err_msg=f'{label} {field}')
            branch,error,drift,counts,terms = result
            key = f'{label} {field}'
            for j,path in enumerate(PATHS):
                lines.append(f'errors {key} {path} '+
                             numbers([*branch[j],*error[j],drift[j]]))
            for j,t in enumerate(TIMES):
                lines.append(f'counts {key} {t} '+' '.join(map(str,counts[j])))
                lines.append(f'terms {key} {t} '+numbers(terms[j]))
            if field=='ice':
                loss = error.mean(axis=1)
                if coarse==3600:
                    primary.append(loss)
                lines.append(f'repair {label} '+numbers([loss[3]-loss[2],loss[3]-loss[1]]))
    decision,_ = classify(primary)
    lines.append('decision '+decision)
    return '\n'.join(lines)+'\n'
