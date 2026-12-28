"""Small checks for the fixed four schedule assignments. No weights or trajectories."""
from fractions import Fraction as F
import ast
from importlib.util import spec_from_file_location,module_from_spec
from math import dist, sqrt
from pathlib import Path

spec=spec_from_file_location('ranking',Path(__file__).with_name('ranking.py'))
r=module_from_spec(spec)
spec.loader.exec_module(r)

POLICIES={'EE':(33,32),'LL':(32,31),'EL':(33,31),'LE':(32,32)}


def independent(c):
    t=10*c-102
    return F(t*t*(6885-2*t),2295**3*255)


def differences(field,target):
    # Subtract branch residuals, rather than differencing two responses.
    def one(code):
        return tuple(a-b for a,b in zip(field(code),target))
    stats={}
    for label,(wet,dry) in POLICIES.items():
        u,v=one(wet),one(dry)
        zero=(0,)*len(u)
        du,dv=dist(u,zero),dist(v,zero)
        stats[label]=(du,dv,(du+dv)/2,dist(u,v))
    return stats


def check_order(stats):
    a,b,c,d=[stats[key] for key in ('EE','LL','EL','LE')]
    assert a[0]==c[0]==0<b[0]==d[0]
    assert a[1]==d[1]<b[1]==c[1]
    assert a[2]<c[2]<d[2]<b[2]
    assert d[3]==0<b[3]<a[3]<c[3]
    return a[3]/b[3]


def normal(c,slope):
    x,y=(float(independent(c))*v for v in slope)
    length=sqrt(1+x*x+y*y)
    return x/length,y/length,1/length


def rough(c,p):
    return (F('.09')+p*independent(c),)


def verify_text(report,summary):
    labels={'Early':'E','Late':'L'}
    symbols={33:'0',32:'U',31:'W'}
    table={}
    for line in report.splitlines():
        if line.startswith(('| Early /','| Late /')):
            names,w,d,endpoint,contrast=[v.strip() for v in line.split('|')[1:-1]]
            key=''.join(labels[name.title()] for name in names.split(' / '))
            assert key not in table
            table[key]=(w,d,endpoint,contrast)
    assert table.keys()==POLICIES.keys()
    # Code separations result from the actual packet table, including
    # the two mixed assignments. Evaluate no material weights here.
    outputs=[line for line in summary.splitlines() if line.startswith('| Minute 32 |')]
    predicted,reference=[[ast.literal_eval(t.strip()) for t in line.split('|')[2:-1]]
                         for line in outputs]
    assert reference==[(33,7,1)]*2
    assert all(t[1:]==(7,1) for t in predicted)
    for key,(i,j) in POLICIES.items():
        assert (i,j)==(predicted[int(key[0]=='L')][0],predicted[2+int(key[1]=='L')][0])
        assert table[key][:2]==(symbols[i],symbols[j])
        assert table[key][2:]=={(33,32):('U/2','U'),(32,31):('(U+W)/2','V'),
                                (33,31):('W/2','W'),(32,32):('U','0')}[i,j]
    for term in ('126013/120943','2.96 times','0.0882','1.04192057 and 1.04192058',
                 'A flat site ties','same readout','outside the fixed-site comparison'):
        assert term in report
    assert '4.19%' in report and '4.19%' in summary
    assert 'nonflat unit normals' in summary and 'shared readout' in summary


def check_text():
    root=Path(__file__).parent
    report=(root/'Ranking.md').read_text(encoding='utf-8')
    summary=(root/'README.md').read_text(encoding='utf-8')
    verify_text(report,summary)
    a,b,c=map(independent,(33,32,31))
    for key,u,v in [('Wet history',a,b),('Mean of both histories',a,c),('Dry history',b,c)]:
        cutoff=(u+v)/(2*a)
        assert f'| {key} | > {float(cutoff):.6f} |' in report
    for old,new in [('4.19%','4.91%'),('U/2','V/2'),('(U+W)/2','(U+V)/2'),
                    ('0.0882','0.882'),('A flat site ties','A flat site wins'),
                    ('(31,7,1)','(33,7,1)'),('nonflat unit normals','all normals')]:
        try:
            verify_text(report.replace(old,new),summary.replace(old,new))
        except AssertionError:
            continue
        raise AssertionError(old)


def main():
    ratio,lo,hi=r.ranking()
    a,b,c=map(independent,(33,32,31))
    assert (a,b,c)==tuple(map(r.envelope,(33,32,31)))
    assert ratio==F(126013,120943)==(a-b)/(b-c)
    assert F('1.04192057')<lo<ratio<hi<F('1.04192058')
    assert round(100*(ratio-1),2)==F('4.19')
    assert round(2+1/ratio,2)==F('2.96')
    assert r.K2==2*F('.21')**2
    # Scalar and geometric comparisons. No sign inference from sampled slopes.
    for p in (F('.18'),F('.42'),F('.66')):
        stats=differences(lambda code:rough(code,p),rough(33,p))
        assert abs(check_order(stats)-float(ratio))<1e-13
        assert abs(stats['LL'][2]/stats['EE'][2]-float(2+1/ratio))<1e-13
    for slope in ((.21,0.),(-.04,.09),(.21,.21),(-.21,-.21),(1e-8,0.)):
        stats=differences(lambda code:normal(code,slope),normal(33,slope))
        assert float(lo)<check_order(stats)<float(hi)
    for flat in (lambda code:normal(code,(0.,0.)),lambda code:rough(32,F('.42'))):
        assert all(v==(0.,)*4 for v in differences(flat,flat(33)).values())
    for predicted,target in ((lambda code:rough(code,F('.42')),rough(33,F('.35'))),
                             (lambda code:normal(code,(.21,0.)),normal(33,(0.,0.)))):
        e=differences(predicted,target)
        assert all(e['EE'][j]>e['LL'][j] for j in range(4))
        shared=differences(lambda code:predicted(33),target)
        assert all(w==d==mean>0 and response==0 for w,d,mean,response in shared.values())
    for mid in ((a+b)/2,(a+c)/2,(b+c)/2):
        for rho in (mid/a-F('.001'),mid/a,mid/a+F('.001')):
            target=rho*a
            # Residuals after subtracting the dry intercept and dividing by
            # a common positive prediction coefficient.
            high,middle,low=(abs(e-target) for e in (a,b,c))
            for delta,cut in [(high-middle,(a+b)/2),
                              ((high+middle)/2-(middle+low)/2,(a+c)/2),
                              (middle-low,(b+c)/2)]:
                assert (delta<0,delta==0)==(target>cut,target==cut)
    # Break registration deliberately. Different site coefficients chosen
    # so that early wet and early dry predictions agree despite unequal codes.
    wet=F('.42')
    dry=wet*a/b
    assert F('.18')<dry<F('.66')
    assert wet*a==dry*b and wet*b!=dry*c
    check_text()
    print('four assignments, three scalar and five normal checks, two tie controls, two target mismatches and changed site')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
