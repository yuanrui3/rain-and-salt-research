"""Scalar replay. Decide visibility directly on the three lamp bytes."""
from math import sqrt,fsum,dist,hypot
from pathlib import Path
from statistics import median
from test_panel_quant import rows
from score import observations


def record(n, m, unit, dual):
    def image(v):
        return tuple(round(255*max(0,fsum(t*x for t,x in zip(v,l)))) for l in unit)
    a,b = image(n),image(m)
    obs = tuple(fsum(w*(i-j) for w,i,j in zip(col,a,b))/255 for col in zip(*dual))
    return tuple(x-y for x,y in zip(n,m)), obs, a!=b


def check(fields):
    _,lights,dual = next(row for row in rows() if row[0]=='ring')
    unit = [tuple(t/hypot(*l) for t in l) for l in lights]
    groups = [[],[]]
    near = false = both = first = second = large = same = 0
    raw,obs,single,energy = [],[],[],[]
    for field in fields.tolist():
        for a,b,c,d in zip(*field,strict=True):
            u,x,s = record(a,b,unit,dual)
            v,y,t = record(c,d,unit,dual)
            raw.append(dist(u,v)**2)
            obs.append(dist(x,y)**2)
            for norm,visible in [(hypot(*u),s),(hypot(*v),t)]:
                energy.append(norm**2)
                if norm > 1e-12:
                    groups[visible].append(norm)
                else:
                    near += norm>0
                    false += visible
            small = min(hypot(*u),hypot(*v))
            if small>1e-12:
                both += 1
                if s!=t:
                    single.append(obs[-1])
                    first += s
                    second += t
                    large += small>1/255
                    same += u==v
    for name,values in zip(('lost','retained'),groups):
        yield f'{name} {len(values)} {median(values):.9f} {max(values):.9f}'
    frac = fsum(z*z for z in groups[0])/fsum(energy)
    yield f'length {frac:.9f} {sum(z>1/255 for z in groups[0])} {near} {false}'
    yield f'visibility {both} {first} {second} {large} {same}'
    def rms(x):
        assert len(x)==2624
        return sqrt(fsum(x)/len(x))
    yield f'drift {rms(raw):.9f} {rms(obs):.9f} {fsum(single)/fsum(obs):.9f}'


def main():
    lines = []
    for arm,frost,_,fields in observations():
        lines.append(arm+' '+frost)
        lines.extend(check(fields))
    assert lines == Path(__file__).with_name('panel-loss.txt').read_text().splitlines()
    print('PASS all ring visibility rows from scalar bytes and dual vectors')


if __name__ == '__main__':
    main()
