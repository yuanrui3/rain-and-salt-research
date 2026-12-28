"""Choose a timing from one history's predicted frost bytes only."""
from schedule_oracle import HERE,sha256,replay,FITS,np

PLAN = 'e8f8fbf26edd2c8a70371236a47840a04e2bb7be683777d9a35fcc0aaf70197e'
S = replay.SURFACE
RULES = ('early','late','smaller','larger')


def choose(fitted,coarse,rule):
    d = abs(fitted.astype(int)-coarse.astype(int))
    early,late = d[:,:2],d[:,2:]
    selected = {'early':np.zeros_like(early,bool),'late':np.ones_like(early,bool),
                'smaller':late<early,'larger':late>early}[rule]
    return selected,late==early


def view(q,gate=None,target=False):
    p = S.packed(q)
    if gate is None:
        gate = S.smooth((p[...,0]/255-.04)/.90)
    m = S.material(p[...,2]/255,gate,'reference' if target else 'neural')
    return S.mm(q)[...,None,None],m[...,3:],m[...,:3]


def score(q,late,ref,gate):
    selected = q[np.arange(len(q))[:,None],2*late.astype(int)+np.arange(2)]
    result = []
    for pred,y in zip(view(selected,gate),ref,strict=True):
        delta = (pred[:,0]-pred[:,1])-(y[:,0]-y[:,1])
        result.append(np.linalg.norm(delta,axis=-1).mean(axis=1))
    return np.stack(result,axis=1)


def capture():
    record = replay.record()
    replay.check(record,replay.fixture())
    ref = record[2][0][2]
    return ref,{arm:q for arm,q,y,f in record[2]}


def evaluate(ref,data):
    target = view(ref,target=True)
    gate = S.smooth((S.packed(ref)[...,0]/255-.04)/.90)
    base = data['coarse']
    for arm in FITS:
        q = data[arm]
        for rule in RULES:
            late,tie = choose(S.packed(q)[...,2],S.packed(base)[...,2],rule)
            for label,g in [('reference',gate),('predicted',None)]:
                a,b = (score(v,late,target,g) for v in (q,base))
                yield arm,rule,label,late,tie,a,b


if __name__=='__main__':
    assert __debug__ and sha256((HERE/'ScheduleProxyPlan.md').read_bytes()).hexdigest()==PLAN
    print('fit rule coverage ties late mixed ice rough normal shading_win all_win')
    for name,rule,g,l,t,a,b in evaluate(*capture()):
        gap = (a-b).mean(axis=0)
        print(name,rule,g,t.sum(),l.sum(),(l[:,0]!=l[:,1]).sum(),
              *(f'{v:.14e}' for v in gap),int(max(gap[1:]) < -1e-9),int(max(gap)<-1e-9))
