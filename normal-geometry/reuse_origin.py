"""Locate schedule equality along the two registered paths."""
import numpy as np
from material_record import write,TILE
from tile_reuse import take
from score import observations,recover,stages
from rough_pair import fields


def same(v):
    return (v[:,:2]==v[:,2:]).reshape(len(v),-1).all(axis=1)


def audit(inputs,n,r,kind):
    cont,byte,gate = inputs
    x = byte if kind=='byte' else cont
    active = (gate[:,:2]>0).any(axis=1)
    assert active.sum()==101 and np.array_equal(gate[:,:2],gate[:,2:])
    raw = write(n,r)
    packed = np.array([take(raw,2*i*TILE,TILE)==take(raw,(2*i+1)*TILE,TILE) for i in range(len(n))])
    rows = [same(cont),same(x),same(x*gate),same(n)&same(r),packed]
    dr = abs(r[:,:2]-r[:,2:]).max(axis=(1,2))
    dn = np.linalg.norm(n[:,:2]-n[:,2:],axis=-1).max(axis=(1,2))
    near = (dr<=1e-12)&(dn<=1e-12)
    seen = np.zeros(len(n),dtype=bool)
    first = []
    for row in rows:
        first.append((row&active&~seen).sum())
        seen |= row
    mismatch = [(a&~b&active).sum() for a,b in zip(rows,rows[1:])]
    new = active&packed&~rows[-2]
    report = [*(int((row&active).sum()) for row in rows),
              'first',*first,'breaks',*mismatch,'near',(active&near).sum(),
              'new',new.sum(),(new&~near).sum(),f'{dr[new].max(initial=0):.12g}',f'{dn[new].max(initial=0):.12g}',
              'single_closed',(active&(gate[:,:2]==0).any(axis=1)).sum()]
    return report,np.stack(rows+[near])


def main():
    inputs = recover()
    print('arm frost reconstruction continuous selected product material packed first_counts nesting_breaks near new above_tol peak_rough peak_normal single_closed')
    for (arm,kind,n1,n2),(key,label,r1,r2) in zip(observations(),fields(),strict=True):
        assert (arm,kind)==(key,label)
        a,x = audit(inputs[arm][0],n1,r1,kind)
        b,y = audit(inputs[arm][1],n2,r2,kind)
        print(arm,kind,1,*a)
        print(arm,kind,2,*b)
        print('disagreement',*(x!=y).sum(axis=1))
    # Only the first order differs. An exactly closed gate masks that difference.
    x = np.array([[.1,.4,.9,.4]])
    for level in [0.,1e-14]:
        gate = np.array([[level,1,level,1]])
        material = stages.material(x,gate)
        assert not same(x)[0]
        assert same(x*gate)[0]==(level==0)
        assert same(material['rough'])[0]==(level==0)
        assert abs(material['rough'][:,0]-material['rough'][:,2]).max()<1e-12
    print('PASS zero and tiny gate controls')


if __name__=='__main__':
    main()
