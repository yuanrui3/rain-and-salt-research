"""Fixed global reference and random balanced surfaces on ordinary nights."""
from coupled_audit_balance import np,scale,summarize,HERE,sha256
from coupled_audit_switch_fixture import stored

PLAN='fc6e52dd4ce2947f810f3914c75cffb8ff4f60eb56a20acf835dfcdd5c04e022'

def main():
    assert __debug__ and sha256((HERE/'CoupledAuditUniformPlan.md').read_bytes()).hexdigest()==PLAN
    data=stored(512)
    ids=np.arange(128)
    rng=np.random.default_rng(27411)
    labels=np.array([rng.permutation(ids%4) for _ in range(32768)],dtype=np.int8)
    for t,key in enumerate(('2s','10s')):
        a,b=[data[m][:,t] for m in ('reference','neural')]
        rows,units=zip(scale(a),scale(b))
        print(key,'moments',*(f'{x:.12f}' for x in summarize(rows,units)))
        x,y=[z[ids,labels].mean(1) for z in (a,b)]
        assert min(abs(x).min(),abs(y).min())>1e-12
        hit=(x>0)&(y>0)
        print(key,'counts',len(x),*(int(v.sum()) for v in
              [x>0,y>0,hit,(x>0)|(y>0),(x==0)|(y==0)]))
        if hit.any():
            i=np.flatnonzero(hit)[0]
            print(key,'first',i,f'{x[i]:.12f}',f'{y[i]:.12f}',''.join(map(str,labels[i])))

if __name__=='__main__':
    main()
