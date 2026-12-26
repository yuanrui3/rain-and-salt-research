"""Check printed rows via integer rounding, polar decoding and half angles."""
from pathlib import Path
import numpy as np
from normal_cells_audit import integer, measure as signed


def independent(raw):
    q = np.array([[integer(x,'B'),integer(y,'B')] for x,y,z in raw])
    x,y = q.T
    r2 = x*x+y*y
    theta = np.arctan2(y,x)
    radius = np.minimum(1,np.sqrt(r2)/127)
    dirs = np.column_stack((radius*np.cos(theta),radius*np.sin(theta),
                            np.sqrt(1-radius*radius)))
    def norm(a):
        return np.sqrt((a*a).sum(axis=1))
    u = raw/norm(raw)[:,None]
    def angle(a,b):
        return 2*np.arctan2(norm(a-b),norm(a+b))
    ids = x*255+y
    i,j = np.where(np.tril(ids[:,None]==ids[None,:],k=-1))
    errors = angle(u,dirs)
    return (len(set(ids)),len(i),max(errors),angle(u[i],u[j]).max(initial=0),
            errors[0],int(sum(r2>16129)),int(sum(r2==16129)))


def verify():
    from joint_score import tables
    from two_channel import measure
    text = Path(__file__).with_name('TwoChannelResults.md').read_text()
    rows = [[s.strip() for s in line.strip('|').split('|')]
            for line in text.splitlines() if line.startswith(('| neural |','| analytic |'))]
    assert len(rows)==36
    totals,sites = rows[:4],rows[4:]
    for mode in ('neural','analytic'):
        original,_ = tables(mode)
        changes = []
        for index,site in enumerate(original[:,:,:3]):
            c = independent(site)
            np.testing.assert_allclose(c,measure(site),rtol=0,atol=1e-11,equal_nan=False)
            b = signed(site,'B')
            e,h = c[2]-b[2],c[3]-b[3]
            changes.append([e,h])
            fields = sites.pop(0)
            assert fields[:2]==[mode,str(index)] and len(fields)==9
            np.testing.assert_allclose(list(map(float,fields[2:4])),[1000*e,1000*h],
                                       atol=5.0002e-7,rtol=0)
            assert list(map(int,fields[4:6]))==[c[0]-b[0],c[1]-b[1]]
            assert fields[6]==f'{min(site[:,2]):.12f}'
            assert list(map(int,fields[7:]))==[c[6],c[5]]
        for ceiling in (0.0001,1e-10):
            ok = np.asarray(changes)<=ceiling
            both = int(np.all(ok,axis=1).sum())
            assert totals.pop(0)==[mode,f'{1000*ceiling:.7f}',str(ok[:,0].sum()),
                                   str(ok[:,1].sum()),str(both)]
            if mode=='neural' and ceiling==0.0001:
                word = 'missed' if both<15 else 'met'
                assert f'C {word} the primary criterion ({both} of 16 neural sites)' in text
    print('Independent direction errors, code counts and paired decisions passed.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify()
