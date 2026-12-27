"""One lost sweep in one branch. Compare available data and common deletion."""
import numpy as np
import speed,study
from sweep_slots import designs

SIGNS = np.array([-1,1,1,-1])


def images(mode,byte,scale):
    values = speed.samples(scale)
    if byte:
        values = np.rint(values*255)/255
    model = study.load_model()
    mat = np.array([study.evaluate(study.UV,f,0,1,model,mode) for f in values.flat])
    data = study.shade(mat.reshape(2,5,2,16,4))
    return data.transpose(0,2,1,4,3).reshape(4,5,4,16)


def scores(data,design):
    # Subtract simultaneous reference per branch before averaging.
    values = data[:,1:]-data[:,:1]
    rows = values[:,np.asarray(design),np.arange(4),:]
    total = rows.mean(axis=1)
    correction = (total[:,None]-rows)/3
    base = np.einsum('b,bji->ji',SIGNS,total)
    delta = SIGNS[:,None,None,None]*correction
    available = base+delta
    common = base+delta.sum(axis=0)
    def rms(v):
        return np.sqrt(np.mean(v*v,axis=(-2,-1)))
    return rms(available),rms(common)


def report(check=None):
    for mode in ('reference','neural'):
        for byte in (False,True):
            for scale in (1.,.5,.25):
                data = images(mode,byte,scale)
                cases = {}
                for label,d in designs():
                    a,c = scores(data,d)
                    cases.setdefault(label,[]).append((a,c))
                if check:
                    check(data,cases)
                print(mode,'byte' if byte else 'continuous',scale)
                for label in ('covered','repeat','other'):
                    a,c = map(np.array,zip(*cases[label]))
                    diff = a-c[:,None,:]
                    win = int((diff>1e-10).sum())
                    loss = int((diff< -1e-10).sum())
                    better = int((a.max(axis=(1,2))-c.max(axis=1)>1e-10).sum())
                    print(label,win,diff.size-win-loss,loss,format(a.max(),'.10g'),
                          format(c.max(),'.10g'),better)


if __name__=='__main__':
    report()
