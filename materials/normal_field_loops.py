"""Independent edge parameterization with composite Simpson weights."""
import numpy as np
import normal_field as n

def simpson(field,uv):
    t=np.linspace(-n.SIDE/2,n.SIDE/2,257)
    s=np.full_like(t,n.SIDE/2)
    weights=np.full_like(t,2.)
    weights[1::2]=4
    weights[[0,-1]]=1
    def edge(u,v,k):
        pts=uv[:,None,:]+np.column_stack([u,v])
        return field(pts.reshape(-1,2))[:,k].reshape(len(uv),257)
    total=edge(t,-s,0)+edge(s,t,1)-edge(t,s,0)-edge(-s,t,1)
    return total@weights*(n.SIDE/768)

def check(seed,f,mode):
    def field(uv):
        return n.slopes(uv,f,seed,mode)
    vals=np.array([n.integrate(field,n.UV,i) for i in (32,64)]+[simpson(field,n.UV)])
    spread=np.ptp(vals,axis=0)
    ok=(spread<1e-10)&(abs(vals).min(axis=0)>1e-8)
    return vals,spread,ok

def main():
    print('phase frost mode qualified max_spread min_absolute inconclusive_indices')
    for case in n.cases():
        vals,spread,ok=check(*case)
        print(*case,ok.sum(),format(spread.max(),'.3e'),format(abs(vals).min(),'.9e'),
              ','.join(map(str,np.flatnonzero(~ok))) or '-')

if __name__=='__main__':
    main()
