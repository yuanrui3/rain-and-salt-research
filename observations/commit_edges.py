"""Change one retained update at a time on the same eight physical steps."""
from commit import CHANNELS,BAND,fixture,evaluate,HERE,np,sha256

PLAN='305f0d70f09608c55d69bc72da53681ed53326dd9e5d03fb433bcd909e129b8b'

def counts(x):
    return tuple(int(y.sum()) for y in (x< -BAND,abs(x)<=BAND,x>BAND))
def changes(m,j):
    idx=np.arange(256)
    off=idx[(idx&(1<<j))==0]
    return off,m[off+(1<<j)]-m[off]
def joint(d):
    return (d[:,[0,2,3]]< -BAND).all(1)

def report(scores,e):
    print('group step_or_nonempty metric lower tied higher min max')
    for t in (64,128,0):
        label=t or 'pooled'
        sel=e[::2,2]==t*60 if t else np.ones(56,bool)
        m=scores[:,sel].mean(1)
        versus=m[1:]-m[0]
        improving=[]
        for j in range(9):
            if j<8:
                off,d=changes(m,j)
                improving.extend((int(k)>>(j+1)).bit_count() for k in off[joint(d)])
            else:
                d=versus
            for channel,col in zip(CHANNELS,d.T,strict=True):
                print(label,j+1 if j<8 else 'nonempty',channel,*counts(col),
                      f'{col.min():.12f}',f'{col.max():.12f}')
        print(label,'joint masks edges minimum_future',int(joint(versus).sum()),len(improving),min(improving,default='-'))

if __name__=='__main__':
    assert __debug__ and sha256((HERE/'CommitEdgesPlan.md').read_bytes()).hexdigest()==PLAN
    inputs=fixture()
    report(evaluate(*inputs),inputs[1])
