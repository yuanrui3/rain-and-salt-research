"""Regret for unknown shares of a fixed noise budget."""
from math import sqrt
import numpy as np
import sweep_joint as j

FIXED = 1/(3+sqrt(3))
K = float(j.noise.slopes()[2][1])*1e-8
LIMIT = 1/3


def model(data):
    parts = []
    for _,d in j.designs():
        w = j.table(d)
        images = (data[:,1:]-data[:,:1])[:,np.array(d),np.arange(4),:]
        delta = np.einsum('ladbrj,b,brji->ladji',w,j.old.SIGNS,images)
        x = delta[0]
        v = 3*(delta[-1]-x)
        parts.append([np.mean(v*v),2*np.mean(x*v),np.mean(x*x)])
    a,b,c = np.mean(parts,axis=0)
    return np.array([[a+3*K,b,c+1e-8+K],[a+9*K,b-6*K,c+K]])


def best(row):
    a,b,_ = row
    assert a>0
    return min(LIMIT,max(0.,-b/(2*a)))


def solve(rows):
    left,right = opt = [best(r) for r in rows]
    def regrets(v):
        return [(v-w)*(a*(v+w)+b) for (a,b,_),w in zip(rows,opt)]
    assert left<=right
    for _ in range(60):
        mid = (left+right)/2
        u,v = regrets(mid)
        if u<v:
            left = mid
        else:
            right = mid
    return [*opt,mid,*(max(regrets(v)) for v in (FIXED,.25,mid))]


def report(check=None):
    print('fixed',*(format(x,'.10g') for x in (FIXED,K*3*FIXED**2,K*3/16)))
    for mode in ('reference','neural'):
        for byte in (False,True):
            for scale in (1.,.5,.25):
                data = j.old.images(mode,byte,scale)
                coeff = model(data)
                values = solve(coeff)
                if check:
                    check(data,coeff,values)
                print(mode,'byte' if byte else 'continuous',scale,*(format(v,'.10g') for v in values))


if __name__=='__main__':
    report()
