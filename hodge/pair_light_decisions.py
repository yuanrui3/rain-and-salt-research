"""Stratified comparisons at full precision, before rounding for display."""
from itertools import product
from math import fsum, isfinite, sqrt
from pathlib import Path
from normal_pair import MODES
from pair_light_controls import GROUPS, comparison

HERE = Path(__file__).resolve().parent
TIMES = (2,8,12,14,16)
MATERIALS = ('analytic','table','neural')
WIDTHS = (0,5)
LAMPS = tuple(str(j+1) for j in range(12))
PAIRS = (('Linear','Chart'),('Arc','Linear'),('Chart','Separate'),('Coupled','Separate'))


def require(ok):
    if not ok:
        raise ValueError('inconsistent lighting record')


def parse(lines):
    clips, data = {}, {}
    for line in lines:
        label, t, mat, method, *rest = line.split()
        key = int(t),mat,method
        if label == 'clip':
            require(key not in clips and len(rest)==4)
            c = tuple(map(int,rest))
            require(min(c)>=0 and max(sum(c[:2]),sum(c[2:]))<=2*221*12)
            clips[key] = c
        else:
            require(label=='score' and len(rest)==5)
            k = (*key,int(rest[0]),rest[1])
            require(k not in data)
            data[k] = tuple(map(float,rest[2:]))
            require(all(isfinite(x) and x>=0 for x in data[k]))
    require(set(clips)==set(product(TIMES,MATERIALS,(*MODES,'source'))))
    require(set(data)==set(product(TIMES,MATERIALS,MODES,WIDTHS,(*LAMPS,*GROUPS))))
    for t,m,w in product(TIMES,MATERIALS,WIDTHS):
        for k in (*LAMPS,*GROUPS):
            require(len({data[t,m,j,w,k][0] for j in MODES})==1)
        for method, group in product(MODES,GROUPS):
            values = [data[t,m,method,w,LAMPS[i]] for i in GROUPS[group]]
            for group_value,col in zip(data[t,m,method,w,group],zip(*values),strict=True):
                require(abs(group_value-sqrt(fsum(x*x for x in col)/len(col)))<=1e-14)
    return clips,data


def report(clips,data):
    def judge(t,m,a,b,w,k,j):
        return comparison(data[t,m,a,w,k][j],data[t,m,b,w,k][j])
    main = [judge(8,'analytic','Linear','Chart',w,g,2) for w,g in product(WIDTHS,GROUPS)]
    yield 'primary Linear Chart '+('pass' if main==['win']*4 else 'fail')
    yield 'all_clips neg_light zero_light neg_half zero_half'
    yield 'total '+' '.join(str(sum(x)) for x in zip(*clips.values()))
    yield 'checks time max_reference max_signed_error'
    for t in (2,14,16):
        subset = [v for k,v in data.items() if k[0]==t]
        yield f'control {t} '+ ' '.join(format(max(s[i] for s in subset),'.17g') for i in (0,2))
    yield 'individual width wins ties losses'
    for w in WIDTHS:
        labels = [judge(8,'analytic','Linear','Chart',w,k,2) for k in LAMPS]
        yield f'lamps {w} '+' '.join(str(labels.count(s)) for s in ('win','tie','loss'))
    yield 'group time material left right width lamps endpoint response left_minus_right_E left_minus_right_D'
    for t,m,(a,b),w,g in product(TIMES,MATERIALS,PAIRS,WIDTHS,GROUPS):
        result = [judge(t,m,a,b,w,g,i) for i in (1,2)]
        diff = [format(data[t,m,a,w,g][i]-data[t,m,b,w,g][i],'.17g') for i in (1,2)]
        yield f'group {t} {m} {a} {b} {w} {g} '+' '.join(result+diff)


if __name__ == '__main__':
    for line in report(*parse((HERE/'pair_light.txt').read_text().splitlines())):
        print(line)
