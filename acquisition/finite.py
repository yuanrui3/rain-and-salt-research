"""A simultaneous shutter over the previously constructed histories."""
from math import log
from pathlib import Path
import numpy as np
import study
from shutter import Shutter

HERE = Path(__file__).resolve().parent
WIDTHS = (0,15,30,45,60,90,120)
LABELS = ('one_AB','one_BA','four_AB','four_BA')


def starts():
    initial = np.array([[-12.,.25]])
    prefix = []
    for history in ('AB','BA'):
        z = initial.copy()
        for i,event in enumerate(history):
            z = study.step(z,event,3600)
            study.same(z[0],study.scalar(history[:i+1],None))
        prefix.append(z[0])
    states = np.stack(prefix)
    return np.vstack([study.step(states.copy(),'C',2400,n) for n in (1,4)])


def read(z,offset):
    state = study.step(z.copy(),'C',120+offset)
    for i,(history,n) in enumerate((('AB',1),('BA',1),('AB',4),('BA',4))):
        study.same(state[i],study.scalar(history,n,120+offset))
    return .85*state[:,1]


def transitions(z):
    centre = 255*read(z,0)
    out = []
    for i,v in enumerate(centre):
        for j in range(255):
            t = 3600/.55*log(v/(j+.5))
            if min(abs(t),abs(abs(t)-120))<1e-8:
                raise ValueError('boundary crossing')
            if abs(t)<120:
                study.same(255*read(z,t)[i],j+.5)
                out.append((t,i,j))
    return sorted(out)


def drift(frost,mode,model):
    # Rows are one AB, one BA, four AB, four BA.
    material = np.stack([study.evaluate(study.UV,x,0,1,model,mode) for x in frost])
    image = study.shade(material)
    return ((image[2]-image[3])-(image[0]-image[1])).ravel()


def measure():
    z = starts()
    saved = z.copy()
    for t in (-120,120):
        read(z,t)
    events = transitions(z)
    cuts = sorted({-120.,120.,*(item[0] for item in events)})
    centre = read(z,0)
    codes = np.array([np.rint(255*read(z,(l+r)/2)) for l,r in zip(cuts,cuts[1:])])
    model = study.load_model()
    output = {}
    stored = [float(row.split()[2]) for row in (HERE/'results.txt').read_text().splitlines()
              if row.startswith('simultaneous drift ')]
    assert len(stored)==2
    for mode,prior in zip(('reference','neural'),stored,strict=True):
        target = drift(centre,mode,model)
        study.same(study.rms(target),prior)
        data = [drift(code/255.,mode,model) for code in codes]
        shutter = Shutter(cuts,data)
        study.same(shutter.average(0),drift(np.rint(255*centre)/255.,mode,model))
        output[mode] = target,shutter,np.asarray(data)
    assert np.array_equal(z,saved)
    return events,codes,output


def emit(events,codes,output):
    for t,i,j in events:
        print('transition',LABELS[i],j+1,j,f'{t:.10f}',f'{abs(t):.10f}')
    for mode,(target,shutter,_) in output.items():
        base = shutter.average(0)
        baseline = study.rms(base-target)
        for h in WIDTHS:
            current = shutter.average(h)
            error = study.rms(current-target)
            change = error-baseline
            direction = 'lower' if change < -1e-10 else 'higher' if change > 1e-10 else 'tie'
            print(mode,h,f'{error:.13e}',f'{study.rms(current-base):.13e}',direction)
        for label,(value,h) in zip(('min','max'),shutter.extrema(target),strict=True):
            print(mode,label,f'{value:.13e}',f'{h:.10f}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    from finite_check import check
    result = measure()
    check(*result)
    emit(*result)
