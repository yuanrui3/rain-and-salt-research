"""Self-terminating precision refinements on a registered shared set."""
from statistics import median
from collections import Counter
from foot_boundary_bounds import HERE,sha256,frames,coded,np

PLAN='674062bb65de8689e64df401135e35adfc884cf0e4932ade213a41828795f5c5'
SCALE=510*256

def setup(seed):
    data=frames(seed)
    records=coded(data,255)
    old,new=(row[2] for row in records)
    retained=np.r_[new[old],np.ones(56,bool)]
    assert old.sum()==110 and new.sum()==56 and retained.sum()==112
    base=np.vstack([np.column_stack([a[k],b[k]]) for a,b,k,_ in records])
    same=np.concatenate([eq[k] for _,_,k,eq in records])
    true=np.vstack([np.column_stack([a[k],b[k]]) for k,_,a,b in data])
    units=np.array([[(p*SCALE)//q for p,q in map(float.as_integer_ratio,map(float,row))] for row in true])
    return base,retained,same,units

def decide(lo,hi,zero,retained):
    lower=np.maximum(0,lo.max(axis=1)-hi.min(axis=1))
    upper=np.maximum(hi[:,0]-lo[:,1],hi[:,1]-lo[:,0])
    lower[zero]=upper[zero]=0
    up=110*lower[110:].sum()>56*upper[:110].sum()
    down=upper[110:].sum()<lower[:110][retained[:110]].sum()
    return bool(up),bool(down)

def encode(info,mode):
    base,keep,same,units=info
    zero=same if mode else np.zeros(166,bool)
    payload=bytearray(same.astype('uint8').tobytes()) if mode else bytearray()
    lo=np.maximum(0,2*base-1)*256
    hi=np.minimum(510,2*base+1)*256
    for step in range(9):
        up,down=decide(lo,hi,zero,keep)
        if (up and down) or step==8:
            return bytes(payload),step,up and down
        selected=(~zero)&(keep if mode==2 and up else True)
        mid=(lo[selected]+hi[selected])//2
        bits=units[selected]>=mid
        payload.extend(bits.astype('uint8').tobytes())
        hi[selected]=np.where(bits,hi[selected],mid)
        lo[selected]=np.where(bits,mid,lo[selected])

def summary():
    for seed in range(201):
        info=setup(seed)
        yield [encode(info,m) for m in range(3)]

def main():
    assert __debug__ and sha256((HERE/'BoundaryRefinePlan.md').read_bytes()).hexdigest()==PLAN
    print('mode failed minimum median mean maximum free_map_mean below equal above phase100 histogram')
    for m,rows in enumerate(zip(*summary())):
        costs=[len(bits) for bits,_,_ in rows]
        hist=Counter(n for _,n,_ in rows)
        avg=sum(costs)/len(rows)
        print(m,sum(not ok for _,_,ok in rows),min(costs),median(costs),f'{avg:.6f}',max(costs),
              f'{avg-166*bool(m):.6f}',sum(v<996 for v in costs),costs.count(996),
              sum(v>996 for v in costs),costs[100],','.join(f'{n}:{hist[n]}' for n in sorted(hist)))

if __name__=='__main__':
    main()
