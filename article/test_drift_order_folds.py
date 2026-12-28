"""Scalar midpoint verification, archive controls and independent reduction."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import sqrt,fsum
from struct import pack,unpack
import numpy as np
from drift_order_folds import HERE,FOLDS,PATHS,check_archive,paths,predictions,describe


@lru_cache(None)
def rounded(x,fmt,root=False):
    # Verify a proposed scalar by exact inequalities at both adjacent
    # midpoints, including a halfway choice and the two signed zeros.
    x = F(x)
    proposal = sqrt(float(x)) if root else abs(float(x))
    bits = 'H' if fmt=='e' else 'I'
    j = unpack('>'+bits,pack('>'+fmt,proposal))[0]
    def value(index):
        if index<0:
            return -value(1)
        return F(unpack('>'+fmt,pack('>'+bits,index))[0])
    y = value(j)
    for step in (-1,1):
        mid = (y+value(j+step))/2
        if root:
            assert mid>0
            mid *= mid
        margin = step*(mid-abs(x))
        assert margin>0 or (margin==0 and j%2==0)
    return -y if x<0 else y


@lru_cache(None)
def scalar(v):
    y = tuple(rounded(a,'e') for a in v)
    out = {}
    for fmt,mode in [('f','wide'),('e','half')]:
        squares = [rounded(a*a,fmt) for a in y]
        total = rounded(rounded(squares[0]+squares[1],fmt)+squares[2],fmt)
        length = rounded(total,fmt,True)
        z = tuple(rounded(a/length,fmt) for a in y)
        out[mode] = tuple(map(float,z))
        if mode=='wide':
            out['repack'] = tuple(float(rounded(a,'e')) for a in z)
    out['raw'] = tuple(map(float,y))
    out['base'] = v
    return out


def scores(y):
    # Wet schedule increment minus dry schedule increment.
    wet = y[:,:,2]-y[:,:,0]
    dry = y[:,:,3]-y[:,:,1]
    return [sqrt(fsum((row*row).flat)/(164*16)) for row in wet-dry]


def check_row(line,k,mode,a,b,flags):
    j,m,first,second,gap,sign,joint = line.split()
    assert (int(j),m)==(k,mode)
    np.testing.assert_allclose([a,b,b-a],list(map(float,(first,second,gap))),atol=1e-16,rtol=0)
    expected = 'H' if b-a>1e-9 else 'L' if a-b>1e-9 else 'T'
    assert sign==expected and int(joint)==int(flags[0]=='L' and flags[1]=='H' and sign=='H')


def rejects(f,*args):
    try:
        f(*args)
    except AssertionError:
        return
    raise AssertionError('mutation escaped')


def run():
    archive = (FOLDS/'scores.txt').read_text()
    ref = archive.splitlines()
    check_archive(archive)
    rejects(check_archive,archive.replace(ref[1].split()[1],'0'*64,1))
    rejects(check_archive,'\n'.join(ref[:-5]))
    lines = (HERE/'drift-order-folds.txt').read_text().splitlines()
    assert len(lines)==171
    assert describe(0.,1e-9,['L','H'])[3:] == ('T',0)
    assert describe(0.,2e-9,['L','H'])[3:] == ('H',1)
    rejects(check_row,'0 base 0 2e-9 2e-9 T 0',0,'base',0.,2e-9,['L','H'])
    controls = (HERE/'drift-order-arithmetic.txt').read_text().splitlines()
    denom = int(controls[0].split()[1])
    nearest = {line.split()[0]:int(line.split()[3]) for line in controls[2:]}
    report = {}
    for k,x,flags in predictions():
        lookup,idx = np.unique(x.reshape(-1,3),axis=0,return_inverse=True)
        oracle = [scalar(tuple(map(float,z))) for z in lookup]
        for n,(name,actual) in enumerate(paths(x)):
            expected = np.array([v[name] for v in oracle])[idx.reshape(-1)].reshape(x.shape)
            assert np.array_equal(actual,expected)
            a,b = scores(expected)
            if name=='base':
                row = ref[5*k+3].split()
                assert row[2]=='byte_normal'
                np.testing.assert_allclose([a,b,b-a],list(map(float,row[3:6])),rtol=0,atol=1.01e-9)
                assert row[-1]==flags[2]
            elif k==0:
                # Every stored path has exact integer coordinates on the
                # binary32 subnormal lattice, allowing a lossless comparison.
                sums = []
                for arm in expected:
                    flat = [[int(float(v)*(1<<149)) for v in z.flat]
                            for z in arm.transpose(1,0,2,3)]
                    sums.append(sum(((c-a0)-(d-b0))**2 for a0,b0,c,d in zip(*flat,strict=True)))
                assert denom==164*16*(1<<298) and sums[1]-sums[0]==nearest[name]
            line = lines[1+5*k+n]
            check_row(line,k,name,a,b,flags)
            if k==0:
                rejects(check_row,line,k,name,b,a,flags)
            report[k,name] = (b-a,*line.split()[-2:])
    assert set(report)=={(k,name) for k in range(33) for name in PATHS}
    for name,line in zip(PATHS[1:],lines[-4:],strict=True):
        diff = []
        count = Counter()
        changes = 0
        for k in range(1,33):
            x,a,c = report[k,'base']
            y,b,d = report[k,name]
            count[a+b] += 1
            changes += c!=d
            diff.append(abs(x-y))
        diff.sort()
        fields = line.split()
        assert fields[0]==name
        assert list(map(int,fields[1:11]))==[count[a+b] for a in 'LTH' for b in 'LTH']+[changes]
        np.testing.assert_allclose(list(map(float,fields[11:])),
                                   [diff[0],(diff[15]+diff[16])/2,diff[-1]],rtol=1e-9,atol=1e-17)


if __name__=='__main__':
    run()
