"""Angular reconstruction, cumulants and exhaustive strict-reversal unions."""
import math
from itertools import product
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'display'))
from audit_balanced import field, study, forecast, trial

EPS = 1e-10


def near(a,b):
    np.testing.assert_allclose(a,b,atol=EPS,rtol=0)


def higher(a,b):
    np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-10)


def cumulants(z):
    # Row means vanish. Cumulants add for independent row choices.
    v,m3,m4,m5,m6 = [(z**j).mean(axis=1) for j in range(2,7)]
    a,b = math.fsum(v),math.fsum(m3)
    c = math.fsum(m4-3*v*v)
    d = math.fsum(m5-10*v*m3)
    e = math.fsum(m6-15*m4*v-10*m3*m3+30*v**3)
    return [0.,a,b,c+3*a*a,d+10*a*b,e+15*a*c+10*b*b+15*a**3]


def polynomial(m,h):
    _,v,s,k,p,q = m
    first = h*(1+v)+2*v-s
    fourth = k-4*s+6*v+1
    mixed = p-4*k+6*s-4*v
    mixed2 = q-4*p+6*k-4*s+v
    return first,h*h*fourth-2*h*mixed+mixed2


def enumerate_all(rows,mu,sd,h,m,expect):
    n,g = rows.shape
    ids = list(product(range(g),repeat=n))
    signed = [math.fsum(row[j] for j,row in zip(choices,rows))/n for choices in ids]
    x = (np.array(signed)-mu)/sd
    higher([(x**i).mean() for i in range(1,7)],m)
    y = (h-x)*(x-1)**2
    higher([y.mean(),(y*y).mean()],expect)
    return {choices for choices,value in zip(ids,signed) if value < -EPS}


def check(d,record,original):
    n,g = d.shape
    gap = math.fsum(d.ravel())/d.size
    assert abs(gap)>EPS  # All archived gaps were ranked.
    signed = d if gap>0 else -d
    # Pairwise differences recover variance without choosing a centering constant.
    pair = signed[:,:,None]-signed[:,None,:]
    sd = math.sqrt(float((pair*pair).sum())/2)/(n*g)
    near([gap,sd],list(map(float,record[:2])))
    near([gap,sd],list(map(float,original[:2])))
    assert sd>0  # All archived assignment distributions vary.
    x = pair.mean(axis=2)/(n*sd)
    m = cumulants(x)
    h = -(EPS+abs(gap))/sd
    a,b = polynomial(m,h)
    higher([*m,a,b],list(map(float,record[2:10])))
    assert b>0
    low = (a/math.sqrt(b))**2 if a>0 else 0.
    near(low,float(record[10]))
    assert low <= 10**float(original[2])+EPS
    events = set()
    if n<512:
        events = enumerate_all(signed,abs(gap),sd,h,m,[a,b])
        assert len(events)==int(original[5]) and low <= len(events)/g**n+EPS
    return low,events


def blocks():
    states = study.base.inputs()
    table = trial.fit(*trial.training())
    for step in (2,10):
        y = states[step]
        target = field(study.material(y,'reference'))
        err = {}
        for arm,z in dict(forecast(step,y),Replay=y).items():
            err[arm,'analytic'] = field(study.material(z,'reference'))-target
            err[arm,'neural'] = field(study.material(z,'neural'))-target
            err[arm,'table'] = field(trial.table_surface(z,study.IDS,table))-target
        for g,sel in [('outside',slice(8,None)),('plane',slice(None,8))]:
            for family,names in [('forecast',('analytic','table','neural')),
                                 ('material',('WeatherFlag','Combined','Replay'))]:
                for name in names:
                    a,b = ((('Combined',name),('WeatherFlag',name)) if family=='forecast'
                           else ((name,'table'),(name,'neural')))
                    data = (abs(err[a])-abs(err[b]))[:,:,sel]
                    night = data.mean(axis=1)
                    for part in (night,night.reshape(32,4,4,-1).mean(axis=(0,2)),
                                 data.mean(axis=(0,1))[None,:]):
                        yield (str(step),g,family,name,str(len(part))),part


def read(path):
    rows, families = {}, {}
    lines = path.read_text().splitlines()[1:]
    for f in map(str.split,lines):
        if f[0]=='family':
            families[f[1],f[2]] = f
        else:
            rows[tuple(f[:5])] = f[5:]
    assert len(lines)==78 and len(rows)==72 and len(families)==6
    return rows,families


def main():
    result,summary = read(HERE/'results.txt')
    base,prior = read(HERE.parent/'sampling'/'results.txt')
    risks = {}
    for key,d in blocks():
        _,group,family,_,n = key
        row = result.pop(key)
        assert len(row)==11
        risk = check(d,row,base.pop(key))
        risks.setdefault((family,n),{}).setdefault(group,[]).append(risk)
    assert not result and not base
    for k,groups in risks.items():
        n = int(k[1])
        row,old = summary.pop(k),prior.pop(k)
        lows = []
        safe,total = 1,1
        for name,g in [('plane',8),('outside',4)]:
            items = groups[name]
            assert len(items)==6
            lows.append(max(item[0] for item in items))
            if n<512:
                count = len(set.union(*(item[1] for item in items)))
                assert lows[-1] <= count/g**n+EPS
                safe *= g**n-count
                total *= g**n
        both = 1-(1-lows[0])*(1-lows[1])
        near([*lows,both],list(map(float,row[6:9])))
        assert (both>.05)==bool(int(row[10]))
        assert both <= 10**float(old[4])+EPS
        if n<512:
            assert [total-safe,total]==list(map(int,old[-2:]))  # No ties in the archive.
            assert both <= (total-safe)/total+EPS
    assert not summary and not prior
    print('PASS 72 angular cumulant checks, 48 exact enumerations and 6 family bounds')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    main()
