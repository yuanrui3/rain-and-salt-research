"""Independent integer rounding, direct pair enumeration and angle summaries."""
from pathlib import Path
import numpy as np


def integer(x,key):
    a,b = float(x).as_integer_ratio()
    if key=='A':
        return ((a+b)*255+b)//(2*b)
    if key=='B':
        magnitude = (254*abs(a)+b)//(2*b)
        return -magnitude if a<0 else magnitude
    raise ValueError('Unknown encoding')


def measure(raw,key):
    q = np.array([[integer(x,key) for x in xyz] for xyz in raw],dtype=np.int64)
    raw = np.asarray(raw)
    def norm(v):
        return np.sqrt(np.sum(v*v,axis=1))
    def separate(a,b):
        return 2*np.arctan2(norm(a-b),norm(a+b))
    rays = raw/norm(raw)[:,None]
    d = 2*q-255 if key=='A' else q
    errors = separate(rays,d/norm(d)[:,None])
    ids = (q[:,0]*256+q[:,1])*256+q[:,2]
    same = (ids[:,None]==ids[None,:])
    i,j = np.where(np.tril(same,k=-1))
    widest = separate(rays[i],rays[j]).max(initial=0.)
    return len(set(ids)),len(i),float(max(errors)),float(widest),float(errors[0])


def verify():
    from joint_score import tables
    from normal_cells_score import score
    text = Path(__file__).with_name('NormalCellsResults.md').read_text()
    rows = [[v.strip() for v in r.strip('|').split('|')]
            for r in text.splitlines() if r.startswith(('| neural |','| analytic |'))]
    assert len(rows)==6
    for mode in ('neural','analytic'):
        tables0,_ = tables(mode)
        original = score(mode)
        stats = {}
        for key in ('A','B'):
            data = np.array([measure(site[:,:3],key) for site in tables0])
            np.testing.assert_allclose(data,original[key],atol=1e-11,rtol=0,equal_nan=False)
            def show(seq):
                return ' / '.join(f'{x*1000:.6f}' for x in seq)
            expected = [mode,key]
            for k in (2,3):
                col = sorted(data[:,k])
                expected.append(show([col[0],(col[7]+col[8])/2,col[-1]]))
            expected.append(show([min(data[:,4]),max(data[:,4])]))
            expected.extend(str(int(x)) for x in (sum(data[:,0]),sum(data[:,1]),sum(data[:,0]==1)))
            assert rows.pop(0)==expected
            stats[key] = data
        gain = stats['A'][:,2]-stats['B'][:,2] > 1e-10
        stable = stats['B'][:,3]-stats['A'][:,3] <= 1e-10
        both = int(sum(gain & stable))
        assert rows.pop(2 if mode=='neural' else 0)==[mode,str(sum(gain)),str(sum(stable)),str(both)]
        if mode=='neural':
            outcome = 'met' if both>8 else 'missed'
            assert f'B {outcome} the primary criterion ({both} of 16 neural sites)' in text
    print('Integer codes, half angles, pair counts and all printed summaries verified.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    verify()
