"""Extrema of paired differences of mean squared drift under changing site selections."""
from itertools import product
from pathlib import Path
import numpy as np
from storm_sites import ALL,PANEL,collect

POLICIES=(('5/6',PANEL,5),('15/16',ALL,15),('5/16',ALL,5),('1/16',ALL,1))


def extrema(x,y,sites,k):
    assert x.shape==y.shape==(164,16)
    order=np.argsort((y-x)[:,sites],axis=1,kind='stable')
    values=[]
    for indices in (order[:,:k],order[:,-k:]):
        chosen=np.array(sites)[indices]
        a,b=(np.take_along_axis(m,chosen,axis=1).mean() for m in (x,y))
        values.append((b-a,np.sqrt(b)-np.sqrt(a),chosen))
    return values


def report(details):
    for tag,name in product(('byte','continuous'),('rough','normal')):
        x,y=[details[m,tag,name][0] for m in ('main','both')]
        for label,sites,k in POLICIES:
            low,high=extrema(x,y,sites,k)
            yield tag,name,label,*low[:2],*high[:2]


if __name__=='__main__':
    details={}
    collect(Path(__file__).resolve().parents[1],details)
    for row in report(details):
        print(*row)
