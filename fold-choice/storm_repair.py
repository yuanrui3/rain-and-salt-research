"""A fixed search for one common time coefficient per storm pair."""
from pathlib import Path
import numpy as np
from storm_normals import archive,cases,errors,optimize,shape,mix,per_pair,verify,close


def main():
    root=Path(__file__).parent
    key=(18027,2,'main')
    limits=archive()[0]
    goals=np.r_[limits['rough'],limits['normal']]
    row=(root/'storm-score.txt').read_text().splitlines()[1].split()
    assert row[:3]==['18027','2','main']
    support=np.array(row[8:11],float)
    (_,a,b,c),=cases([key])
    _,_,w,s=optimize(errors(a,c),errors(b,c),limits['rough'])
    close(s,support)
    u,v,t=map(shape,[a,b,c])
    first=per_pair(mix(u,v,w),t).mean(1)
    prior=(root/'storm-normals.txt').read_text().splitlines()[1].split()[1:]
    close(first,np.array(prior,float))
    grid=np.arange(101)/100
    costs=np.array([per_pair(mix(u,v,np.full(164,z)),t) for z in grid])
    for j in range(201):
        weight=np.r_[support+.01,0.,0.,j/20]
        choices=grid[np.einsum('gcs,c->gs',costs,weight).argmin(0)]
        for i,r in enumerate(grid):
            coeff=w*(1-r)+r*choices
            values=per_pair(mix(u,v,coeff),t).mean(1)
            if np.all(values<goals-1e-11):
                assert coeff.min()>=0 and coeff.max()<=1
                verify(u,v,t,coeff,values)
                print('pass',j,i)
                print('scores',*(f'{x:.15f}' for x in values))
                print('coefficients',*(f'{x:.17g}' for x in coeff))
                return
    print('unresolved')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
