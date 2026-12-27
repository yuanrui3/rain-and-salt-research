"""Compare actual integer-second observation schedules during the thaw."""
from patch_replay import np,study,load_model,fixture,decode
from cell import advance,rates

END = 11040
PERIODS = (10,30,60,300)


def series(z,e,step):
    power = rates(e)[0]
    assert np.all(power>0)
    if step:
        event = e.copy()
        event[:,2] = 10
        samples = [z]
        for _ in range(END//10):
            samples.append(advance(samples[-1],event,10))
        q = np.stack(samples)[np.arange(END+1)//10]
    else:
        blocks = []
        for t in np.array_split(np.arange(END+1),24):
            event = np.tile(e,(len(t),1))
            event[:,2] = np.repeat(t,len(e))
            blocks.append(advance(np.tile(z,(len(t),1)),event,0))
        q = np.concatenate(blocks).reshape(END+1,len(e),2)
    frozen = q[:,:,0]<0
    assert not (frozen[1:]&~frozen[:-1]).any()
    when = np.sum(frozen,axis=0) if step else np.maximum(0,-3600*z[:,0]/power)
    return q,frozen,when


def detail(left,right):
    a,x,t = left
    b,y,u = right
    valid = x[0]&(t<=END)&(u<=END)
    diff = u[valid]-t[valid]
    mismatch = x!=y
    codes = [study.SURFACE.packed(z[mismatch])[:,[0,2]] for z in (a,b)]
    report = [int((~x[0]).sum()),int((x[0]!=y[0]).sum()),int(valid.sum()),
              int(((t>END)&(u>END)).sum()),int(((t>END)!=(u>END)).sum()),
              *(f'{v:.9f}' for v in (diff.mean(),abs(diff).mean(),abs(diff).max())),
              int(mismatch.sum()),int((codes[0]!=codes[1]).any(axis=1).sum())]
    union = np.flatnonzero(mismatch.any(axis=0))
    yield 'events',*report,','.join(map(str,union)) or '-'
    for d in PERIODS:
        counts = np.array([mismatch[k::d].any(axis=0).sum() for k in range(d)])
        yield 'offsets',d,counts[0],counts.min(),f'{counts.mean():.9f}',counts.max()
    for j in np.flatnonzero(x[0]):
        yield 'melt',j,*(f'{v:.9f}' if v<=END else 'censored' for v in (t[j],u[j]))


if __name__=='__main__':
    z,_,events = fixture(load_model())
    e = events['thaw']
    for step in (0,10):
        base = series(z,e,step)
        for bits in (8,9):
            for row in detail(base,series(decode(z,bits,'both'),e,step)):
                print(step,bits,*row)
