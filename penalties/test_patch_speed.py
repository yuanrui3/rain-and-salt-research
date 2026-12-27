"""Scalar rate reconstruction and all occupied bin extremes."""
from math import ceil,exp
from pathlib import Path
from patch_speed import fixture,load_model,weather,sample,MAX,np
from test_patch_envelope import maximum
from test_patch_return import path,smooth
from test_patch_memory import codes


def verify(q,e,bits,orig,v):
    h,r = q
    off,x,seconds,air,water,sun,cloud,wind,rain,rh,frost = e
    assert (seconds,water,sun,cloud,wind,rain,rh,frost)==(11040,2,-.5,.5,4,0,85,0)
    effective = wind*(.12+.88*(off+x-off*x))
    net = (11+.34*effective)*air+(.57+2.15*off+.34*effective)*water-20*(1-.84*cloud)
    assert abs(net*3600/306000+v)<1e-12
    gap,bound,record = sample(q,e,bits,orig,v)
    if h>=0:
        assert gap==bound==0
        return gap,bound,record
    _,f,d = codes(q)
    vals = np.arange(MAX+1)
    admitted = vals[np.floor(.5+vals/MAX*d)==f]
    key = np.arange(len(admitted))*(1<<bits)//len(admitted)
    _,starts,n = np.unique(key,return_index=True,return_counts=True)
    selected = np.repeat(admitted[starts+(n-1)//2],n)
    if orig:
        actual = np.array([r])
        y = selected[[len(admitted)-1-np.argmin(abs(admitted[::-1]/MAX-r))]]
    else:
        ix = sorted(set(starts)|set(starts+n-1))
        actual = admitted[ix]/MAX
        y = selected[ix]
    assert bound==ceil(maximum(-h,v,.23,184/60)*abs(actual-y/MAX).max())
    # Evolve by a one-minute recurrence and scan time before grid index.
    z = np.stack([actual,y/MAX])
    largest = -1
    for minute in range(1,185):
        z = .85+(z-.85)*exp(-.23/60)
        raw = 216.75*smooth((-h+minute*v/60)/1.6)*z
        a,b = np.floor(.5+raw).astype(int)
        i = np.argmax(abs(a-b))
        if abs(a[i]-b[i])>largest:
            largest = abs(a[i]-b[i])
            expected = (minute,'original' if orig else round(actual[i]*MAX),y[i],a[i],b[i],f'{air:.10f}')
            if largest>1:
                inputs = [(h,u) for u in (actual[i],y[i]/MAX)]
                end = [list(path(state,e,False))[minute-1] for state in inputs]
                for j,(heat,rime) in enumerate(end):
                    assert abs(codes((heat,rime))[2]*rime-raw[j,i])<1e-9
                stepped = [codes(list(path(state,e,True))[minute-1])[1] for state in inputs]
                expected += (f'{min(abs(raw[:,i]%1-.5)):.10f}',abs(stepped[0]-stepped[1]))
    assert largest==gap and expected==record
    return gap,bound,record


if __name__=='__main__':
    z,_,events = fixture(load_model())
    rows = []
    for v in (1.,1.5,2.):
        cold = weather(events['cold'],v)
        rows.append(['speed',v,f'{min(cold[:,3]):.10f}',f'{max(cold[:,3]):.10f}'])
        for b in (5,6):
            for o in (0,1):
                cases = [verify(q,e,b,o,v) for q,e in zip(z,cold)]
                gap = max(x[0] for x in cases)
                i = next(i for i,x in enumerate(cases) if x[0]==gap)
                rows.append([b,o,gap,sum(x[0]>1 for x in cases),max(x[1] for x in cases),i,*cases[i][2]])
    assert [' '.join(map(str,r)) for r in rows]==Path(__file__).with_name('patch-speed.txt').read_text().splitlines()
