"""Effect of shading on the signed action contrast error."""
from coupled_audit import np,fields,indices,load_model,sha256,HERE,ROOT

PLAN='59837f6e2743f51281dd96b1c20a00aae1a5a0b2ffd30ba411dbc9ffa20b3e64'
def measures(data,start):
    weights=load_model()
    rows=indices(data)[np.arange(start,start+128)]
    out=[]
    for j in range(4):
        def contrast(state,mode):
            v=fields(data,np.full(128,j),rows,state,mode,weights)[...,3]
            return v[:,1]-v[:,0]
        truth=contrast('finer','reference')
        def pernight(a):
            return np.abs(a).mean((0,2))
        def score(state):
            d=contrast(state,'reference')
            n=contrast(state,'neural')
            return pernight(d-truth),pernight(n-truth),pernight(d-n)
        ds,ns,bs=score('stream')
        dc,nc,bc=score('coarse')
        out.append((ds-dc,ns-nc,bs+bc))
    return np.array(out).transpose(1,2,0)

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditTransferPlan.md').read_bytes()).hexdigest()==PLAN
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
        data=dict(raw)
    print('split quantity original free_min free_max')
    for name,start in [('test',512),('longer',640)]:
        d,n,b=measures(data,start)
        assert np.all(abs(n-d)<=b+1e-12)
        for label,x in zip(('D','N','B','D-B','D+B'),(d,n,b,d-b,d+b),strict=True):
            home=np.arange(len(x))
            values=x[home,home%4].mean(),x.min(1).mean(),x.max(1).mean()
            print(name,label,*(f'{v:.12f}' for v in values))
        print(name,'flips',np.count_nonzero(d*n<0),'ties',np.count_nonzero((d==0)|(n==0)))
if __name__=='__main__':
    main()
