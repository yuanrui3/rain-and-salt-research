"""Exercise schedule labels and the complete table with invented weather only."""
import numpy as np
from cross_clock_report import inputs,evaluate,lines
from test_cross_clock_core import invalid,material,shade,advance


def fixture():
    n = 8
    history = np.zeros((2*n,5,11))
    history[:,3] = [.25,.7,1920.,-2.,1.5,0.,.6,3.,0.,85.,.05]
    history[::2,1,8] = history[1::2,2,8] = 2
    history[:8:2,1,3] = history[1:8:2,2,3] = -1
    history[8::2,1,3] = history[9::2,2,3] = 1
    folds = np.arange(n)%4
    ref = np.broadcast_to([[-1.,.18],[-1.,.3]],(n,2,2)).copy()
    states = {}
    for name,change in [('main',.01),('both',.02),('scaled',.03),('coarse',0.)]:
        x = np.tile(ref,(1,2,1))
        x[:,2,1] += change
        states[name] = x
    design = np.zeros((n,4,15))
    design[:,:,2:13] = history[::2,3,None]
    design[:,:,4] = [1440,1440,480,480]
    design[:,:,13:] = states['coarse']
    return history,folds,design,ref,states


def main():
    history,folds,x,ref,states = fixture()
    e = inputs(history,folds,x,ref,states)
    invalid(lambda:inputs(history,np.roll(folds,1),x,ref,states))
    invalid(lambda:inputs(history,folds,x[:,[2,3,0,1]],ref,states))
    invalid(lambda:inputs(history,folds,x,ref,dict(states,coarse=states['main'])))
    corrupted = history.copy()
    corrupted[1,3,9] += 1
    invalid(lambda:inputs(corrupted,folds,x,ref,states))
    gate = np.array([[0.,0.],[1.,0.],[0.,1.],[1.,1.]]*2)
    out = evaluate(e,gate,ref,states,advance,material,shade)
    table = [s.split() for s in lines(out)]
    assert len(table)==158
    assert len({tuple(row[:3]) for row in table[1:49]})==48
    assert len({tuple(row[:4]) for row in table[50:]})==108
    for mode,control,clock,metric,d,direction,flip in table[50:]:
        value = float(d)
        assert direction==('lower' if value< -1e-12 else 'higher' if value>1e-12 else 'tie')
        if clock=='fixed' or metric=='copy_drift':
            assert flip=='no'
    for mode,(scores,comparisons) in out.items():
        # Every arm receives the same early state in this fixture.
        assert all(np.allclose(m[:,2],scores['both'][:,2],rtol=0,atol=1e-12) for m in scores.values())
        assert scores['coarse'][0,0]==0 and scores['main'][0,0]>0
    print('PASS invented layout, rejected swaps, 48 measurements and 108 comparisons')


if __name__=='__main__':
    main()
