"""Export per-night scores for exact comparisons across arithmetic environments."""
from coupled_audit_switch import np,scores,ROOT

if __name__=='__main__':
    with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
        data=dict(raw)
    for start in (512,640):
        for mode,values in scores(data,start).items():
            for i,row in enumerate(values):
                print(start+i,mode,*(float(x).hex() for x in row.flat))
