"""Independent arithmetic audit of the rounded feature table."""
from decimal import Decimal as D
from itertools import product, combinations
from pathlib import Path


def sign(x):
    assert abs(abs(x)-D('1e-9'))>D('1e-12')
    return int(x>D('1e-9'))-int(x<-D('1e-9'))


def audit(path):
    rows=iter(line.split() for line in path.read_text().splitlines())
    names='ice byte_rough byte_normal continuous_rough continuous_normal contrast_error'.split()
    assert next(rows)==['seed','partition',*names,'main_error','both_error']
    seeds=range(18024,18040)
    folds=range(4)
    cells={}
    for s,k in product(seeds,folds):
        i,j,*v=next(rows)
        assert (int(i),int(j))==(s,k) and len(v)==8
        a=cells[s,k]=list(map(D,v))
        assert abs(a[7]-a[6]-a[5])<=D('1.5e-12')
    for k in folds:
        totals=[sum([sign(cells[s,k][j]) for j in (0,t,t+1)]==[-1,1,1] for s in seeds)
                for t in (1,3)]
        assert next(rows)==['joint',str(k),*map(str,totals)]
    assert next(rows)=='metric lower tied higher mixed_seeds seed_share partition_share remainder_share'.split()
    def energy(values):
        return sum((x-y)**2 for x,y in combinations(values,2))/len(values)
    for j,name in enumerate(names):
        a=[[cells[s,k][j] for k in folds] for s in seeds]
        flat=[x for row in a for x in row]
        counts=[list(map(sign,flat)).count(t) for t in (-1,0,1)]
        mixed=sum(sign(min(r))<0<sign(max(r)) for r in a)
        row=next(rows)
        assert len(row)==8 and row[:5]==[name,*map(str,counts),str(mixed)]
        total=energy(flat)
        rem=sum((a[i][k]-a[i][l]-a[h][k]+a[h][l])**2
                for i,h in combinations(range(16),2) for k,l in combinations(folds,2))/64
        parts=[energy(list(map(sum,a)))/4,energy(list(map(sum,zip(*a))))/16,rem]
        assert abs(sum(parts)-total)<D('1e-25')
        for value,printed in zip(parts,row[5:],strict=True):
            assert abs(value/total-D(printed))<D('5e-7')
    label,v=next(rows)
    assert label=='coarse' and D(v)>0
    for j,name in enumerate(['main','both'],6):
        signs=[sign(r[j]-D(v)) for r in cells.values()]
        assert next(rows)==['vs_coarse',name,*[str(signs.count(t)) for t in (-1,0,1)]]
    assert not list(rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit(Path(__file__).with_name('feature-draw.txt'))
