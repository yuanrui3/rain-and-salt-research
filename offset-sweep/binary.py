"""Independent offset replay without first rounding the predicted codes."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from math import lcm
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'penalties'))
import study

GRID = 10**6


def prepare():
    # Reuse the fitted models. Evaluate the two possible code levels separately.
    with redirect_stdout(StringIO()):
        design,folds,ref,_,_ = study.inputs()
        predicted = study.crossfit(design,folds,ref)
    module = study.SURFACE
    support = module.smooth((module.packed(ref)[...,0]/255.-.04)/.90)
    mask = np.concatenate((support,support),axis=1)
    levels,fields = [],[]
    for arm in ('main','both'):
        q = predicted[arm]
        w = np.clip(np.maximum(-q[:,:,0],0.)/1.6,0.,1.)
        x = 255*(.85*q[:,:,1]*(w*w*(3.-2.*w)))
        base = np.floor(x)
        assert base.max()<255 and base.min()>=0
        levels.extend(float(v) for v in x.flat)
        fields.append([module.material((base+j)/255,mask,'neural') for j in range(2)])
    assert len(levels)==1312
    return levels,np.asarray(fields)


def partition(values):
    # Every code is a rational number whose denominator is a power of two.
    # A common multiple also accommodates the earlier millionth-code grid.
    unit = lcm(GRID,*(x.as_integer_ratio()[1] for x in values))
    quantum = unit//GRID
    actual = [int(F(x)*unit) for x in values]
    grid = [((2*a+quantum)//(2*quantum))*quantum for a in actual]
    assert all(2*abs(x-y)<=quantum for x,y in zip(actual,grid))
    cuts = sorted({0,unit}|{(-x)%unit for x in actual+grid})
    return unit,actual,grid,cuts


def directions(codes,base,fields):
    c = np.array(codes,dtype=np.int64).reshape(2,164,4)
    flag = c-base
    assert np.all((flag==0)|(flag==1))
    v = np.where(flag[...,None,None]==1,fields[:,1],fields[:,0])
    diff = (v[:,:,2]-v[:,:,0])-(v[:,:,3]-v[:,:,1])
    frost = c[:,:,2]+c[:,:,1]-c[:,:,3]-c[:,:,0]
    squared = np.stack([(frost/255.)**2,np.sum(diff[...,3]**2,axis=2)/16,
                        np.sum(diff[...,:3]**2,axis=(2,3))/16],axis=-1)
    signs = []
    for sample in (squared,np.delete(squared,30,axis=1)):
        a,b = np.sqrt(np.mean(sample,axis=1))
        row = [1 if t>1e-9 else -1 if t< -1e-9 else 0 for t in b-a]
        signs.extend(row+[row[0] if len(set(row))==1 else 0])
    return signs


def compare():
    inputs,fields = prepare()
    unit,actual,grid,cuts = partition(inputs)
    base = np.array([x//unit for x in actual]).reshape(2,164,4)
    counts = [[[0]*3 for _ in range(8)] for _ in range(2)]
    changed = [0,0]
    for left,right in zip(cuts,cuts[1:]):
        a = [(x+left)//unit for x in actual]
        b = [(x+left)//unit for x in grid]
        width = right-left
        if a!=b:
            changed[0] += width
            if any(x!=y and (i//4)%164!=30 for i,(x,y) in enumerate(zip(a,b))):
                changed[1] += width
        exact = directions(a,base,fields)
        snapped = exact if a==b else directions(b,base,fields)
        for rows,signs in zip(counts,(exact,snapped)):
            for row,label in zip(rows,signs):
                row[1-label] += width
    table = (ROOT/'results.txt').read_text(encoding='ascii').splitlines()[2:]
    assert len(table)==8
    print('subset channel binary_positive binary_other binary_negative')
    for i,line in enumerate(table):
        name,channel,*parts = line.split()
        assert name==('all','omit30')[i//4]
        assert channel==('input','rough','normal','joint')[i%4]
        a,b = [rows[i] for rows in counts]
        assert sum(a)==sum(b)==unit
        assert [x*GRID for x in b]==[int(x)*unit for x in parts[4:7]]
        assert max(abs(x-y) for x,y in zip(a,b))<=changed[i//4]
        assert changed[i//4]*GRID<=int(parts[7])*unit
        # The original grid used the conservative bound for both claims.
        # Here test actual support for each confirmed claim.
        if parts[8]=='majority':
            assert 2*a[0]>unit
        if parts[9]=='reversal':
            assert a[2]>0
        print(name,channel,*(f'{x/unit:.9f}' for x in a))
    print('fraction_with_changed_codes',*(f'{x/unit:.9f}' for x in changed))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    compare()
