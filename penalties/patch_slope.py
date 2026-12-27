"""Full-coverage normal storage and directional error."""
from patch_light import signal,np,MODES,PHASES,UV,load_model,evaluate

FORMATS = ('xyz','xy','s6','s7','s8')


def fields(mode,model):
    return np.stack([evaluate(np.tile(UV,(218,1)),np.repeat(np.arange(218)/255,16),
                              phase,1,model,mode) for phase in PHASES]).reshape(-1,4)


def rounded(x,b):
    m = 2**b-1
    return np.floor(m*x+.5)/m


def compressed(n,key):
    if key=='float':
        return n
    if key in ('xy','xyz'):
        a = 2*rounded((1+n)/2,8)-1
        if key=='xy':
            z = 1-np.sum(a[:,:2]**2,axis=1)
            assert z.min()>0
            a[:,2] = np.sqrt(z)
            return a
    else:
        v = n[:,:2]/n[:,2:]
        assert abs(v).max()<=.21
        step = .21/(2**(int(key[1])-1)-1)
        a = np.column_stack((np.floor(v/step+.5)*step,np.ones(len(n))))
    return a/np.linalg.norm(a,axis=1,keepdims=True)


def score(data):
    n,r = data[:,:3],data[:,3]
    assert n[:,2].min()>0 and r.min()>0 and r.max()<1
    base = signal(n,r)
    for key in (*FORMATS,'float'):
        a = compressed(n,key)
        angle = np.degrees(2*np.arcsin(np.linalg.norm(a-n,axis=1).max()/2))
        options = {'s6':(0,8,12),'s7':(0,8,10),'float':(8,)}.get(key,(0,8))
        for bits in options:
            b = rounded(r,bits) if bits else r
            delta = abs(signal(a,b)-base)
            p,c,i,j = np.unravel_index(delta.argmax(),(4,218,16,33))
            yield key,bits,f'{angle:.8f}',f'{np.mean(delta**2)**.5:.8f}',f'{delta.max():.8f}',PHASES[p],c,i,j


if __name__=='__main__':
    model = load_model()
    for mode in MODES:
        for row in score(fields(mode,model)):
            print(mode,*row)
