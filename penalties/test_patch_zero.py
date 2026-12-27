"""Independent signed integer grid replay and ranking checks."""
from test_patch_slope import reference,normalize,oracle,Path,load_model,np


def check():
    root = Path(__file__).parent
    old = {(s[0],s[1]):s[3:6] for s in (x.split() for x in (root/'patch-slope.txt').read_text().splitlines()) if s[2]=='8'}
    rows = iter((root/'patch-zero.txt').read_text().splitlines())
    model = load_model()
    for mode in ('neural','reference'):
        v,n,r = reference(model,mode)
        exact = oracle(n,r)
        b = np.trunc(255*r+.5)/255
        scores = {}
        for key,x in [('xy',n[:,:2]),('slope',v)]:
            for w in (1.,.21):
                for kind in ('unsigned','signed'):
                    parts = next(rows).split()
                    assert parts[:4]==[mode,key,str(w),kind]
                    k = 255 if kind=='unsigned' else 254
                    # Midpoints in physical units with half-open bins.
                    q = np.searchsorted(w*(np.arange(1,k+1)*2-k-1)/k,x,side='right')
                    a = (2*q-k)*w/k
                    p = np.column_stack([a,np.ones(len(a))])
                    if key=='xy':
                        p[:,2] = np.sqrt(1-(a*a).sum(axis=1))
                    else:
                        p = normalize(p)
                    d = abs(oracle(p,b)-exact)
                    angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(n,p),axis=1),(n*p).sum(axis=1)))
                    row = []
                    def rms(y):
                        return np.linalg.norm(y)/np.sqrt(y.size)
                    for start in (0,1):
                        use = np.arange(len(p))//16%218>=start
                        row.extend((angle[use].max(),rms(d[use]),d[use].max()))
                    row.extend((rms(d[:,1:]),d[0,0]))
                    np.testing.assert_allclose(row,list(map(float,parts[4:])),rtol=0,atol=6e-9)
                    scores[key,w,kind] = np.array(row)
                    if (key,w,kind)==('xy',1.,'unsigned'):
                        assert old[mode,'xy']==parts[4:7]
                    if (key,w,kind)==('slope',.21,'signed'):
                        assert old[mode,'s8']==parts[4:7]
        for index in (1,2,4,5):
            best = min(r[index] for r in scores.values())
            assert [k for k,r in scores.items() if r[index]<=best+1e-10]==[
                ('slope',.21,'signed' if index==1 else 'unsigned')]
            for key in ('xy','slope'):
                for kind in ('unsigned','signed'):
                    assert scores[key,.21,kind][index]+1e-10<scores[key,1.,kind][index]
    assert not list(rows)


if __name__=='__main__':
    check()
