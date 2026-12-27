"""Random direction versus simultaneously present directional lights."""
from itertools import combinations
from patch_drift import read,light,np


def gram(fields):
    s = light(fields,'float')
    z = s[:,:,0]-s[:,:,1]
    x = (z[:,1]-z[:,0]).reshape(2624,33)
    return x.T @ x/len(x)


def minimum(q,ids):
    best = None
    for i,j in combinations(ids,2):
        curvature = q[i,i]-2*q[i,j]+q[j,j]
        weights = [0.,1.]
        if curvature>0:
            u = (q[j,j]-q[i,j])/curvature
            if 0<u<1:
                weights.append(u)
        for t in weights:
            p = np.zeros(33)
            p[i],p[j] = t,1-t
            row = (p @ q @ p,i,j,t)
            if best is None or row<best:
                best = row
    return best


def result(a,b):
    q = a-b
    d = q.diagonal()
    def metrics(p):
        return [f'{v:.15e}' for v in (np.sqrt(p @ a @ p),np.sqrt(p @ b @ p),p @ d,p @ q @ p)]
    for i,v in enumerate(d):
        print('single',i,f'{v:.15e}')
    for name,ids in [('all',range(33)),('ring-only',range(1,33))]+[
            (str(t),range(1+8*i,9+8*i)) for i,t in enumerate((5,15,30,60))]:
        p = np.zeros(33)
        p[list(ids)] = 1/len(ids)
        print('group',name,*metrics(p))
    for sign,label in [(0,'any'),(1,'positive'),(-1,'negative')]:
        ids = np.flatnonzero(d*sign>1e-12) if sign else range(33)
        best = minimum(q*(sign or 1),ids)
        if best is None:
            print(label,'empty')
        else:
            _,i,j,t = best
            p = np.zeros(33)
            p[i],p[j] = t,1-t
            print(label,i,j,f'{t:.15e}',*metrics(p))


if __name__=='__main__':
    pred,_ = read()
    result(gram(pred['both']),gram(pred['main']))
