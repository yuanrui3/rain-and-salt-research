"""Out-and-back rigid rotation with fresh or retained headers."""
import numpy as np
from hold_policy import step
from pair_storage import PAIRED, metrics
from pair_rotation import rotation
from panel_quant import contrast
from score import observations

PATH = [i/4 for i in range(41)]+[i/4 for i in range(39,-1,-1)]


def count(a,b):
    return int((a!=b).any(axis=-1).sum())


def run(field,name,hold,path=PATH):
    previous = None
    switches = 0
    moments = []
    errors = []
    for angle in path:
        r = rotation(angle)
        x = field @ r.T
        header,y = step(x,name,previous,hold)
        a,_,d = metrics(x,y)
        errors.append((a,d))
        flat = y @ r
        if previous is None:
            first,initial = header,flat
        else:
            switches += count(previous,header)
            jump = flat-last
            e = np.linalg.norm(jump,axis=-1)
            c = np.linalg.norm(contrast(jump),axis=-1)
            moments.append(((e**2).mean(),(c**2).mean(),e.max(),c.max()))
        previous,last = header,flat
    m = np.array(moments)
    a,d = np.array(errors).T
    failed = ((a>.01)|(d>.1)).sum()
    back = np.sqrt(np.mean(((last-initial)**2).sum(axis=-1)))
    return switches,*np.sqrt(m[:,:2].mean(axis=0)),*m[:,2:].max(axis=0),a.max(),d.max(),back,count(first,previous),failed


def main():
    print('arm frost format policy changes endpoint_rms chord_rms endpoint_peak chord_peak angle relative return_rms headers_failed_return accuracy_failures')
    for arm,kind,field,_ in observations():
        for name in PAIRED:
            for hold in (False,True):
                label = 'retain' if hold else 'refresh'
                try:
                    zero = run(field,name,hold,[0,0,0])
                    assert not any(zero[:5]+zero[7:])
                    stats = run(field,name,hold)
                except ValueError as error:
                    print(arm,kind,name,label,'rejected',error)
                    continue
                print(arm,kind,name,label,stats[0],*(f'{v:.12f}' for v in stats[1:8]),*stats[8:])


if __name__=='__main__':
    main()
