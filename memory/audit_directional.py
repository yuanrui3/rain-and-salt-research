"""Check spectra without an eigensolver, reusing fitted states and materials."""
from math import fsum
from order_score import ROOT, fit


def minors(entries,shift):
    a,b,c,d,e,f = entries
    a,d,f = a-shift,d-shift,f-shift
    return a,a*d-b*b,a*d*f+2*b*c*e-a*e*e-d*c*c-f*b*b


def check(entries,spectrum):
    assert min(minors(entries,1e-12))>0
    assert abs(fsum(entries[i] for i in (0,3,5))-spectrum[3])<1e-15
    previous = 0.
    for index,value in enumerate(spectrum[:3]):
        left,right = value-1e-15,value+1e-15
        assert previous<left
        sign = (-1)**index
        assert sign*minors(entries,left)[2]>0
        assert sign*minors(entries,right)[2]<0
        previous = right


def audit():
    source = (ROOT/'memory/directional.txt').read_text().splitlines()[1:]
    data = {(int(s),m,int(n)):list(map(float,x)) for s,m,n,*x in map(str.split,source)}
    states = fit.base.inputs()
    for step in (2,10):
        w,z = fit.inputs(step)
        y = states[step]
        same = [min(255,int(a*256))==min(255,int(b*256)) for a,b in z]
        ref = fit.material(y,'reference')[...,:3]
        fits = [fit.forecast(w,z,y,m,8)[0] for m in ('uniform','ordered')]
        for mode in ('reference','neural'):
            def error(p):
                diff = fit.material(p,mode)[...,:3]-ref
                return diff[:,:,1]-diff[:,:,0]
            u,o = map(error,fits)
            for group in (True,False,None):
                ids = [i for i,b in enumerate(same) if group is None or b==group]
                entries = []
                for j in range(3):
                    for k in range(j,3):
                        gain = u[...,j]*u[...,k]-o[...,j]*o[...,k]
                        site = gain[ids].mean(axis=(0,1))
                        entries.append(fsum(site)/64)
                check(entries,data.pop((step,mode,len(ids))))
    assert not data


if __name__=='__main__':
    check([1,0,0,2,0,3],[1,2,3,6])
    for matrix,roots in [([-1,0,0,2,0,3],[-1,2,3,4]),([1,0,0,2,0,3],[1,2.1,2.9,6])]:
        try:
            check(matrix,roots)
        except AssertionError:
            continue
        raise ValueError('accepted an invalid comparison')
    audit()
    print('PASS shifted leading minors and 36 determinant brackets')
