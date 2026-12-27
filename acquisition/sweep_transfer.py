"""Full-offset timing weights applied to the duration sensitivity grid."""
import numpy as np
import sweep_robust as model
import study,window_grid,window_check

TIMES = (0,-105,-35,35,105)
TOL = 1e-16


def images(k,mode,byte):
    start = window_grid.saved(k)
    copy = start.copy()
    net = study.load_model()
    def state(t):
        z = study.step(start.copy(),'C',120+t)
        study.same(z,[window_check.state(k,i,t) for i in range(4)])
        assert np.all(z[:,0]<-1.6)
        return z
    blocks = []
    for t in TIMES:
        f = .85*state(t)[:,1]
        assert np.min(abs(255*f-np.floor(255*f)-.5))>1e-10
        if byte:
            f = np.rint(255*f)/255
        material = np.array([study.evaluate(study.UV,v,0,1,net,mode) for v in f])
        image = study.shade(material)
        fields = []
        for i in range(4):
            v = .85*window_check.state(k,i,t)[1]
            fields.append(window_check.scalar_row(round(255*v)/255 if byte else v,mode))
        study.same(image.reshape(4,64),fields)
        blocks.append(image.transpose(0,2,1))
    for t in reversed(TIMES):
        state(t)
    assert np.array_equal(copy,start)
    return np.stack(blocks,axis=1)


def regret(curves,x):
    result = []
    for row in curves:
        a,b,_ = row
        y = model.best(row)
        result.append((x-y)*(a*(x+y)+b))
    return max(result)


def report(check=None):
    for mode in ('reference','neural'):
        for byte in (False,True):
            original = model.j.old.images(mode,byte,1.)
            calibrated = model.solve(model.model(original))[2]
            base = images(8,mode,byte)
            study.same(base,original)
            study.same(model.solve(model.model(base))[2],calibrated)
            print(mode,'byte' if byte else 'continuous',format(calibrated,'.10g'))
            weights = (calibrated,model.FIXED,.25)
            counts = np.zeros((2,3),int)
            for k in range(2,15):
                if k==8:
                    continue
                data = images(k,mode,byte)
                curves = model.model(data)
                scores = [regret(curves,w) for w in weights]
                if check:
                    check(data,weights,scores)
                for j,v in enumerate(scores[1:]):
                    counts[j,0 if scores[0]<v-TOL else 2 if scores[0]>v+TOL else 1] += 1
                print(k,*(format(v,'.10g') for v in scores))
            print('win-tie-loss',*counts.flat)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    report()
