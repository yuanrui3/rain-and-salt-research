"""Recompute roughness with separate contractions and scalar distance sums."""
from math import tau, fsum, floor
import numpy as np
from audit_order import ROOT, study, rows, response, distance, coefficients


def neural(points,seed,net):
    phase = np.random.default_rng(seed).uniform(0,tau,4)
    angles = np.array([[tau*(a*x+b*y)+p for (a,b),p in zip(
        [(3.1,1.7),(-1.9,5.7),(7.9,-2.3),(6.4,8.2)],phase)] for x,y in points])
    fixed = np.concatenate([np.sin(angles),np.cos(angles)],axis=1)
    bias = np.einsum('si,ij->sj',fixed,net['w1'][:-1])+net['b1']
    def evaluate(pair):
        f = np.asarray(pair)[:,None,None]
        first = np.tanh(bias+(2*f-1)*net['w1'][-1])
        second = np.tanh(np.einsum('ksi,ij->ksj',first,net['w2'])+net['b2'])
        residual = np.einsum('ksi,i->ks',second,net['w3'][:,2])+net['b3'].ravel()[2]
        rough = .09+f[:,:,0]*(.42+.16*np.clip(residual,-1.5,1.5))
        u,v = np.clip(rough,.04,1)
        return [pair[1]-pair[0],*((v-u)/8)]
    return evaluate


def check():
    with np.load(ROOT/'materials/calibration.npz',allow_pickle=False) as data:
        net = dict(data)
    maps = [(list(zip(*coefficients(uv,100+j))),neural(uv,100+j,net))
            for j,uv in enumerate(study.base.trial.pairs.coordinates())]
    saved = rows('material_order.txt')
    states = study.base.inputs()
    for step in (2,10):
        y = states[step]
        weather,z = study.inputs(step)
        predictions = [study.forecast(weather,z,y,m,8)[0] for m in ('uniform','ordered')]
        groups = {121:[],391:[],512:[]}
        for i in range(512):
            sites,model = maps[i%4]
            ref = [response(p,sites) for p in y[i]]
            def measure(pair):
                analytic = [response(p,sites) for p in pair]
                learned = [model(p) for p in pair]
                def worst(x,y):
                    return max(distance(a,b) for a,b in zip(x,y))
                return worst(analytic,ref),worst(learned,ref),worst(analytic,learned)
            (a,n,b),(c,m,d) = [measure(pred[i]) for pred in predictions]
            values = a-c,b,d,a-c-b-d,n-m
            same = len({min(255,floor(x*256)) for x in z[i]})==1
            groups[121 if same else 391].append(values)
            groups[512].append(values)
        for count,group in groups.items():
            assert len(group)==count
            row, = [r for r in saved if r[:2]==[str(step),str(count)]]
            for column,value in zip(zip(*group),row[2:7],strict=True):
                assert abs(fsum(column)/count-float(value))<=5.01e-10
            for k in (3,4):
                assert sum(int(v[k]>1e-10) for v in group)==int(row[k+4])


if __name__=='__main__':
    check()
    print('PASS separate neural contractions, scalar distances and win counts')
