"""Couple the four endpoint scenarios across all sites on the same plane."""
from pathlib import Path
import numpy as np

from spatial import squared, enclosure, widths, sign, overlap
from paired import BRANCHES, audit, explicit, old, prepare, study
from reliability import run as reliability

HEADER = ('step fit signal sites positive negative zero mixed '
          'tol_positive tol_negative tol_zero tol_mixed A B D gap fraction widthA widthB widthD')
CHANNELS = ('frost','roughness','normal')


def interval_check(norms,result,unit):
    """Return C and its two sign decisions, checking a separate root enclosure."""
    for bits in (48,96,192,384,768,1536,3072):
        lo,hi = enclosure(norms,bits)
        scale = unit << bits
        if not result:
            if not lo<=0<=hi:
                raise ArithmeticError('unconfirmed tie')
            return 0.,0,0
        if lo<=0<=hi:
            continue
        if sign(lo)!=result:
            raise ArithmeticError('sign disagreement')
        lower,upper = sorted((abs(lo)*10**10,abs(hi)*10**10))
        if lower<=scale<upper:
            continue
        return (lo+hi)/(2*scale),result,result if lower>scale else 0
    raise ArithmeticError('unresolved enclosure')


def integers(records):
    if not np.isfinite(records).all():
        raise ValueError('nonfinite endpoints')
    exponent = np.frexp(records)[1]
    bits = max(0,53-int(exponent.min()))
    unit = 1<<bits
    def encode(x):
        a,b = float(x).as_integer_ratio()
        assert unit%b==0
        return a*(unit//b)
    return np.frompyfunc(encode,1,1)(records),unit


def triples(records):
    # axes: reference / correct / swapped, night, order, action, site, component
    if (records.ndim!=6 or records.shape[0]!=3 or records.shape[2:4]!=(2,2)
            or records.shape[-1] not in (1,3) or not records.size):
        raise ValueError('bad endpoint array')
    ints,unit = integers(records)
    true,clean,swapped = ints[:,:,:,1]-ints[:,:,:,0]
    r = (clean[:,0]-true[:,0])-(clean[:,1]-true[:,1])
    diff = swapped-clean
    return r,diff[:,0],diff[:,1],unit


def exact(records):
    r,u,v,unit = triples(records)
    output = []
    for a,b,c in zip(*(z.reshape(-1,z.shape[-1]).tolist() for z in (r,u,v)),strict=True):
        norms,orientation = squared(a,b,c)
        row = interval_check(norms,orientation,unit)
        if len(a)==1:
            val = overlap(a[0],b[0],c[0])
            assert row==(val/unit,sign(val),sign(val) if abs(val)*10**10>unit else 0)
        output.append(row)
    return np.array(output).reshape(*r.shape[:2],3)


def direct(records):
    ref,*values = records
    losses = []
    for i,j in BRANCHES:
        scenarios = np.stack((values[i][:,0],values[j][:,1]),axis=1)
        residual = old.interaction(scenarios)-old.interaction(ref)
        losses.append(np.linalg.norm(residual,axis=-1))
    a,b,c,d = losses
    return (a-b)+(d-c)


def counts(mask):
    mixed = (mask.min(axis=1)<0)&(mask.max(axis=1)>0)
    return (*(int((mask==k).sum()) for k in (1,-1,0)),int(mixed.sum()))


def measure(records):
    raw = exact(records)
    z = raw[:,:,0]
    np.testing.assert_allclose(z,direct(records),atol=1e-13,rtol=0)
    ordinary,stable = [counts(raw[:,:,j]) for j in (1,2)]
    a,b,d,gap = np.array(widths(z.tolist()))/z.size
    independent = (abs(z.mean()),np.abs(z.mean(1)).mean(),np.abs(z).mean())
    np.testing.assert_allclose([a,b,d,b+gap],[*independent,d],atol=1e-13,rtol=0)
    assert 0<=a<=b+1e-13 and b<=d+1e-13 and stable[-1]<=ordinary[-1]
    assert (gap>0)==(ordinary[-1]>0)
    return (*ordinary,*stable),(a,b,d,gap)


def replay():
    # Archive comparability with the same absolute tolerance as the earlier runner.
    previous = Path(__file__).with_name('results.txt').read_text('ascii').splitlines()
    for saved,built in zip(previous,reliability().splitlines(),strict=True):
        if saved==built:
            continue
        for x,y in zip(saved.split(),built.split(),strict=True):
            if x!=y and not abs(float(x)-float(y))<=1e-12:
                raise ArithmeticError('prior score changed')
    return previous


def verify_slopes(lines,step,channel,values):
    key = 'interaction' if channel=='frost' else channel
    rows = {s.split()[3]:float(s.split()[5]) for s in lines
            if s.startswith(f'{step} adaptive {key} ') and len(s.split())==14}
    a,b = abs(rows['shared']-rows['exclusive']),rows['largest']-rows['smallest']
    np.testing.assert_allclose([a,b],values[:2],rtol=0,atol=1e-10)


def inputs(arrays):
    fields = []
    for i,z in enumerate(arrays):
        mode = 'neural' if i else 'reference'
        f = study.material(z,mode)
        other = audit.render(z.reshape(-1,2),mode).reshape(512,2,2,64,4)
        np.testing.assert_allclose(f,other,rtol=0,atol=1e-12)
        fields.append(f)
    fields = np.stack(fields)
    yield 'frost',np.stack(arrays)[...,None,None]
    yield 'roughness',fields[...,3:4]
    yield 'normal',fields[...,:3]


def report():
    prior = replay()
    _,packs = prepare()
    lines = [HEADER]
    for step,(y,_,preds,_,record) in packs.items():
        clean = [preds['Combined'],preds['Swapped']]
        alt = [explicit(record,i,i)[1] for i in (0,1)]
        np.testing.assert_allclose(alt,clean,rtol=0,atol=1e-8)
        for name,pair in (('original',clean),('svd',alt)):
            for signal,arr in inputs([y,*pair]):
                hits,values = measure(arr)
                verify_slopes(prior,step,signal,values)
                a,b,d,gap = values
                fraction = 'undefined' if not d else f'{gap/d:.14e}'
                fmt = lambda v:f'{v:.14e}'
                items = (step,name,signal,arr.shape[-2],*hits,*map(fmt,values),
                         fraction,*map(fmt,(a/10,b/10,d/10)))
                lines.append(' '.join(map(str,items)))
    return '\n'.join(lines)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    print(report())
