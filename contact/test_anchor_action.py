"""Independent all-phase search and reconstruction of action radii."""
from pathlib import Path
from math import dist,fsum
import numpy as np
from anchor_phase import phase_codes,conflicts,EDGES,replay,reference

HERE = Path(__file__).parent
ACTIONS = ('add','half','dry','clear')


def cases(mode):
    archive = {}
    for filename,index in [('anchor-phase.txt',6),('anchor-forward.txt',8)]:
        for line in (HERE/filename).read_text().splitlines():
            row = line.split()
            if row[0]==mode:
                assert int(row[1]) not in archive
                archive[int(row[1])] = int(row[index])
    assert sorted(archive)==list(range(100,261))
    for seed,n in sorted(archive.items()):
        q,diff = phase_codes(mode,seed)
        same,edges,sep = conflicts(q)
        ids = np.flatnonzero(edges&~sep.any(axis=1))
        assert len(ids)==n and not same.any() and diff==0
        for k in ids:
            a,b = EDGES[k]
            overlaps = abs(q[a,:,None]-q[b,None,:])<=2
            np.fill_diagonal(overlaps,False)
            for i,j in np.argwhere(overlaps):
                yield seed,a,b,int(i),int(j),q


def independent(mode,seed,s,x):
    z = np.arange(17)/16
    y = replay.evaluate(np.tile(replay.UV[s],(17,1)),z,seed,z>0,replay.NET,mode=mode)
    after = [x+min(8,16-x),x-(x+1)//2,x-min(4,x),0]
    return [[k-x,*(y[k]-y[x])] for k in after]


def main():
    lines = iter((HERE/'anchor-action-v2.txt').read_text().splitlines())
    for mode in ('neural','reference'):
        observed = []
        for seed,a,b,i,j,q in cases(mode):
            line = next(lines).split()
            assert line[:2]==['case',mode]
            phase,c,s,t,u,v,*common = map(int,line[2:])
            assert (phase,s,t,u,v)==(seed,a,b,i,j)
            for point,level in ((a,i),(b,j)):
                x,y = reference.POINTS[point]
                h,k = reference.POINTS[c]
                assert abs(x-h)+abs(y-k)<=1
                assert all(abs(code-z)<=1 for code,z in zip([*q[point],q[point,level]],common,strict=True))
            first,second = independent(mode,seed,a,i),independent(mode,seed,b,j)
            result = []
            for k,(x,y) in enumerate(zip(first,second,strict=True)):
                row = next(lines).split()
                assert row[:2]==['effect',str(k)]
                d = [x[0]-y[0],fsum((x[4],-y[4])),dist(x[1:4],y[1:4])]
                radii = [abs(t)/2 for t in d]
                np.testing.assert_allclose(list(map(float,row[2:])),d+radii,rtol=0,atol=1e-12)
                result.append(radii)
            observed.append(result)
        for k,action in enumerate(ACTIONS):
            for j,channel in enumerate(('level','rough','normal')):
                row = next(lines).split()
                vals = [x[k][j] for x in observed]
                assert row[:4]==['radius',mode,action,channel]
                assert list(map(int,row[4:6]))==[len(vals),sum(t>1e-12 for t in vals)]
                np.testing.assert_allclose(list(map(float,row[6:])),[min(vals),max(vals)],atol=1e-12,rtol=0)
    assert not list(lines)
    print('PASS archived conflict counts, all transcripts, signed effects and radii')


if __name__=='__main__':
    main()
