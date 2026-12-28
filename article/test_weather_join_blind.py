"""Independent endpoint check for all 19,680 late transpositions."""
from contextlib import redirect_stdout
from io import StringIO
from weather_join_blind import HERE,analyze,replay,np

def main():
    assert __debug__
    with redirect_stdout(StringIO()) as text:
        residual,raw=analyze()
    assert text.getvalue()==(HERE/'weather-join-blind.txt').read_text()
    frames={}
    for name,q,ref,_ in replay.record()[2]:
        if name not in ('coarse','main','both'):
            continue
        packed=replay.SURFACE.packed(ref)
        gate=replay.SURFACE.smooth((packed[...,0]/255-.04)/.90)
        target=replay.SURFACE.material(packed[...,2]/255,gate,'reference')
        predicted=replay.SURFACE.material(replay.SURFACE.packed(q)[...,2]/255,np.tile(gate,(1,2)),'neural')
        frames[name]=predicted,target
    hidden=gate[:,1]==0
    assert hidden.sum()==75
    for name,(f,t) in frames.items():
        assert np.all(f[hidden,3]==[0.,0.,1.,.09])
        assert np.all(t[hidden,1]==[0.,0.,1.,.09])
        for i in range(16):
            for j in range(i):
                for keep,subtract in ((raw,False),(residual,True)):
                    passed=keep[:,i,j]
                    assert np.array_equal(passed,hidden) and np.array_equal(passed,keep[:,j,i])
                    moved=np.array([j,i])
                    ids=np.array([i,j])
                    delta=(f[:,2,ids]-f[:,3,moved])-(f[:,0,ids]-f[:,1,ids])
                    baseline=(f[:,2,ids]-f[:,3,ids])-(f[:,0,ids]-f[:,1,ids])
                    if subtract:
                        delta-=((t[:,0,ids]-t[:,1,moved])-(t[:,0,ids]-t[:,1,ids]))
                    if name=='coarse':
                        assert np.array_equal(np.all(delta==0,axis=(1,2)),passed)
                    assert np.array_equal(delta[passed],baseline[passed])

if __name__=='__main__':
    main()
