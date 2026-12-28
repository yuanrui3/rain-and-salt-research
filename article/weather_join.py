"""Common dry-first site permutation over the original weather table."""
from schedule_oracle import HERE,sha256,replay,np
from fractions import Fraction as Q
import sys
sys.path.insert(0,str(HERE.parent/'contact'))
from registration import assign

PLAN='80992977ba3d3737cf35ec04df7d368e8f0b19533c409455b3a9e1c8e2264927'
METHODS=('main','both','coarse')
FIELDS={'rough':slice(3,None),'normal':slice(0,3)}

def data():
    record=replay.record()
    replay.check(record,replay.fixture())
    out={}
    for name,q,ref,fine in record[2]:
        if name in METHODS:
            packed=replay.SURFACE.packed(ref)
            gate=replay.SURFACE.smooth((packed[...,0]/255-.04)/.90)
            target=replay.study.material(packed[...,2],gate,'reference')
            forecast=replay.study.material(replay.SURFACE.packed(q)[...,2],np.tile(gate,(1,2)),'neural')
            out[name]=forecast,np.tile(target,(1,2,1,1))
    return out

def matrix(pred):
    wet=pred[:,2]-pred[:,0]
    dry=pred[:,3]-pred[:,1]
    diff=wet[:,:,None]-dry[:,None,:]
    return np.sum((diff*diff).sum(axis=-1),axis=0)

def solve(tables,sign):
    unit=max(float(v).as_integer_ratio()[1] for m in tables[:2] for v in m.flat)
    a=[[sign*(int(float(b)*unit)-int(float(m)*unit)) for b,m in zip(row1,row0)]
       for row1,row0 in zip(tables[1],tables[0])]
    ids,x,y=assign(a)
    return ids,x,y,unit

def measure(tables,ids):
    vals=[sum(Q(float(row[j])) for row,j in zip(a,ids))/(164*16) for a in tables]
    rms=[float(v)**.5 for v in vals]
    return [float(vals[1]-vals[0]),*rms,100*(rms[1]/rms[0]-1)]

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'WeatherJoinPlan.md').read_bytes()).hexdigest()==PLAN
    predictions=data()
    print('field choice moved square_gap main both coarse percent order')
    for field,select in FIELDS.items():
        tables=[matrix(predictions[m][0][...,select]) for m in METHODS]
        for tag,sign in [('registered',0),('min',1),('max',-1)]:
            ids=solve(tables,sign)[0] if sign else list(range(16))
            print(field,tag,sum(i!=j for i,j in enumerate(ids)),
                  *(f'{v:.14e}' for v in measure(tables,ids)),','.join(map(str,ids)))
