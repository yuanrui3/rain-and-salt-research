"""Uniform centred exposure of a real vector field constant between jumps."""
import numpy as np


class Shutter:
    """Cuts span [-radius, radius]. Each row holds one interval's field."""
    def __init__(self, cuts, rows):
        t = np.asarray(cuts,dtype=float)
        f = np.asarray(rows,dtype=float)
        if (t.ndim!=1 or len(t)<2 or not np.isfinite(t).all()
                or not (np.diff(t)>0).all() or t[-1]!=-t[0] or (t==0).any()):
            raise ValueError('require symmetric limits, sorted cuts, no centre jump')
        if f.ndim!=2 or f.shape[0]!=len(t)-1 or not f.shape[1] or not np.isfinite(f).all():
            raise ValueError('one finite vector per interval')
        self.edges = np.unique(np.abs(t))
        self.base = f[np.searchsorted(t,0)-1].copy()
        self.pieces = []
        lo = 0.
        integral = np.zeros_like(self.base)
        for hi in self.edges:
            mid = (lo+hi)/2
            indices = np.searchsorted(t,[-mid,mid])-1
            mean = (f[indices[0]]+f[indices[1]])/2
            # Half of the integral through h is mean*h + intercept.
            self.pieces.append((lo,hi,mean,integral-lo*mean))
            integral += (hi-lo)*mean
            lo = hi

    def average(self,h):
        if not 0<=h<=self.edges[-1]:
            raise ValueError('outside support')
        if h<=self.edges[0]:
            return self.base.copy()
        _,_,u,v = self.pieces[np.searchsorted(self.edges,h)]
        return u+v/h

    def extrema(self,reference):
        ref = np.asarray(reference,dtype=float)
        if ref.shape!=self.base.shape or not np.isfinite(ref).all():
            raise ValueError('target shape or value')
        candidates = [0.,*self.edges]
        for lo,hi,u,v in self.pieces[1:]:
            n = v@v
            if n>0:
                reciprocal = (ref-u)@v/n
                if 1/hi<reciprocal<1/lo:
                    candidates.append(1/reciprocal)
        values = [(float(np.sqrt(np.mean((self.average(h)-ref)**2))),float(h))
                  for h in sorted(candidates)]
        return min(values),max(values,key=lambda pair:pair[0])
