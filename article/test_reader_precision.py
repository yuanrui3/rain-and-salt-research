"""Rebuild decimal cells as integer intervals and check the abstract."""
from pathlib import Path
from itertools import product
from reader_precision import summarize
from reader_digits import report

ROOT=Path(__file__).resolve().parent
SCALE=2*10**20

def integer_cell(text):
    mantissa,_,exponent=text.partition('e')
    digits=mantissa.replace('.','')
    places=len(mantissa.split('.')[1])-int(exponent or '0')
    unit=10**(20-places)
    x=2*int(digits)*unit
    return x-unit,x+unit

def even(x,y):
    q,r=divmod(x,y)
    if 2*r>y or (2*r==y and q%2):
        return q+1
    return q

def certify(pair,target):
    (x,X),(y,Y)=pair
    direction=Y<x if target==-79 else y>X
    pct=False
    if target is not None and x>0:
        pct=(2000*y>(2000+2*target-1)*X and 2000*Y<(2000+2*target+1)*x)
    return direction,pct

def verify(root):
    text=(root/'ShortPaper.md').read_text()
    abstract=text.split('## Abstract')[1].split('## 1.')[0]
    assert 'reduced the root mean square change in the thickness contrast by 7.9%' in abstract
    assert 'grew by 16.5% and 18.1%' in abstract
    weather=(root.parent/'penalties/weather.txt').read_text().splitlines()
    stages=(root.parent/'penalties/stages.txt').read_text().splitlines()
    data=(root/'reader-precision.txt').read_text().splitlines()
    digits=(root/'reader-digits.txt').read_text().splitlines()
    assert data==list(summarize(root)) and digits==list(report(root))
    table=[line.split('|')[2:6] for line in text.splitlines() if line.startswith(('| Lower weight |','| Higher weight |'))]
    assert len(table)==2
    for j,(key,target) in enumerate(zip(('ice','error','rough','normal'),(-79,None,165,181),strict=True)):
        printed=[integer_cell(r[j].strip()) for r in table]
        intervals=[]
        for k,arm in enumerate(('main','both')):
            if j==1:
                line,=[r.split() for r in weather if r.startswith(f'errors {arm} average ')]
                interval=integer_cell(line[6])
            else:
                line,=[r.split() for r in weather if r.startswith(f'modes {arm} {key} ')]
                label=key if not j else 'byte_'+key
                stage,=[r.split() for r in stages if r.startswith(f'rms all {label} ')]
                a,b=integer_cell(line[-1])
                c,d=integer_cell(stage[3+k])
                interval=max(a,c),min(b,d)
            assert printed[k][0]<=interval[0]<=interval[1]<=printed[k][1]
            intervals.append(interval)
        for src,pairs in [('table',printed),('archive',intervals)]:
            line,=[r.split() for r in data if r.startswith(key+' '+src+' ')]
            s,p=certify(pairs,target)
            assert line[2:4]==[str(int(s)),str(int(p)) if target is not None else 'na']
            (x,X),(y,Y)=pairs
            for val,num,den in ((line[4],y,X),(line[5],Y,x)):
                scaled=int(val.replace('.',''))
                assert 2*abs(scaled*den-10**12*(num-den))<=den
        flags=[]
        tests=[]
        counts=[]
        for n in range(3,12):
            unit=SCALE//10**n
            sets=[range(even(a,unit),even(b,unit)+1) for a,b in intervals]
            results=[certify([(2*i-1,2*i+1),(2*k-1,2*k+1)],target) for i,k in product(*sets)]
            counts.append(str(len(results)))
            sign=all(s for s,p in results)
            pct=all(p for s,p in results)
            tests.append((sign,pct))
            flags.append('?' if len(results)>1 else 'P' if pct else 'D' if sign else '-')
        assert key+' digits '+''.join(flags) in data
        first=[str(max([2]+[3+k for k,row in enumerate(tests) if not row[m]])+1) for m in range(2)]
        if target is None:
            first[1]='na'
        assert ' '.join([key,','.join(counts),*first]) in digits
    witnesses=[list(map(int,r.split()[2:])) for r in digits if r.startswith('witness rough ')]
    assert len(witnesses)==3 and {w[-1] for w in witnesses}=={165,166}
    for x,y,t in witnesses:
        assert even(x,100)==66049 and even(y,100)==76980
        assert even(1000*(y-x),x)==t

if __name__=='__main__':
    assert __debug__
    verify(ROOT)
