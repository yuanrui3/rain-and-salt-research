"""A simple time-uniform depth constraint with separate flag schedules."""
from patch_codec import dictionary,N,np
from patch_range import fixture,load_model,groups,cover,GRID
from patch_offset import intervals
from patch_replay import study,render,MODES
from cell import advance


def make(right):
    a,b = [],[]
    start = 0
    while start<N:
        a.append(start)
        b.append(right[start])
        start = right[b[-1]]+1
    return np.array(a),np.array(b)


def expand(pair):
    a,b = pair
    return np.repeat(b,np.diff(np.r_[a,N]))


def cost(k):
    bits = (k-1).bit_length()
    payload = 4+8192*bits
    table = (N+7)//8
    return bits,payload+table,payload+2*table


def guards(e,minute):
    every = np.minimum.reduce([intervals(e,step,GRID)[2] for step in (0,10)])
    for label,flags in [('none',N-1),('minute',minute),('second',every)]:
        right = np.minimum(GRID+3,flags)
        yield label,right,make(right)


def witness(e,model,index,t,r):
    event = np.tile(e[18],(2,1))
    event[:,2] = t
    z = np.array([[-(1600+i)/1000,r] for i in (10671,index)])
    codes = study.SURFACE.packed(advance(z,event,0))[:,[0,2]].astype(int)
    result = [index,*codes.ravel()]
    for mode in MODES:
        a,b = render(codes,mode,model)
        diff = abs(a-b)
        result.extend([diff[:,3].max(),diff[:,:3].max()])
    return result


if __name__=='__main__':
    model = load_model()
    e = fixture(model)[2]['thaw']
    old = dictionary()
    flag = list(groups(model))[-1][-1][2]
    print('direct',4+8192*14)
    print('original',len(old[0]),*cost(len(old[0])))
    for name,right,pair in guards(e,flag):
        k,_,uniform = cover(right)
        assert k==len(pair[0])
        print(name,k,*cost(k),uniform)
        if name=='minute':
            a,b = expand(old),expand(pair)
            print('changes',(a!=b).sum(),*(len(set(x)^set(y)) for x,y in zip(old,pair)))
            for t,r in ((11036,0.),(11039,.5)):
                for label,d in [('original',a),('guard',b)]:
                    print(t,label,*witness(e,model,d[10671],t,r))
