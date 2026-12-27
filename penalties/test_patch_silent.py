"""Direct scalar mismatch samples, archive joins and material control."""
from math import ceil,exp
from pathlib import Path
import numpy as np
from patch_replay import fixture,study,load_model,render
from patch_codec import dictionary,N
from test_patch_timing import crossing
from test_patch_return import smooth
from cell import advance


def rime(event,step,r):
    _,_,_,air,_,sun,_,_,rain,rh,frost = event
    liquid = rain*smooth((air+1)/2)
    k = (.23+.8*max(0,sun)+.22*liquid+.12*max(air,0))/3600
    target = min(1,max(0,rh*.01*(1-smooth(6*sun))*smooth(-air/3)+.4*(rain-liquid)+frost))
    def value(sec):
        factor = (1-k*step)**(sec//step) if step else exp(-k*sec)
        return target+(r-target)*factor
    return value


def check():
    model = load_model()
    events = fixture(model)[2]
    starts,reps = dictionary()
    decoded = np.array(reps)[np.searchsorted(starts,np.arange(N),side='right')-1]
    global_gap = max(abs(decoded-np.arange(N)))
    archive = Path(__file__).with_name('patch-offset.txt').read_text().splitlines()
    rows = iter(Path(__file__).with_name('patch-silent.txt').read_text().splitlines())
    for mode in ('neural','reference'):
        value = render(np.array([[0,0]]),mode,model)
        assert value.shape==(1,64,4) and (value==[128,128,255,23]).all()
    for name,e in events.items():
        for step in (0,10):
            row = next(rows).split()
            assert row[:2]==[name,str(step)]
            idx = next(k for k,s in enumerate(archive) if s.startswith(f'summary {step} {name} '))
            count = int(archive[idx].split()[4])
            seconds = sum(int(s.split()[2]) for s in archive[idx+3:idx+63])
            assert int(row[2])==global_gap and list(map(int,row[4:6]))==[count,seconds]
            if name=='cold':
                assert row[3:9]==['0','0','0','0','-1','-1']
                for event in e:
                    z = advance(np.array([[-1.6,0.]]),event[None],step)
                    assert z[0,0]<-1.6
                continue
            pairs = samples = total = 0
            witness = []
            for j,event in enumerate(e):
                speed = 1/crossing((-1.,0.),event)
                values = [rime(event,step,r) for r in (0.,.5,1.)]
                for i,m in enumerate(decoded.tolist()):
                    a,b = sorted((i,m))
                    if step:
                        a,b = [10*ceil((1600+x)/(10000*speed)) for x in (a,b)]
                        valid = a<b and a<=11040
                        first,end = a,b
                    else:
                        valid = a<b and (1600+a)/1000<=11040*speed
                        first,end = [ceil((1600+x)/(1000*speed)) for x in (a,b)]
                    if valid:
                        pairs += 1
                        witness.append((-abs(m-i),i,j))
                    if first<min(11041,end):
                        total += 1
                        samples += min(11041,end)-first
                        depth = (1600+max(i,m))/1000-first*speed
                        assert 0<depth<=abs(m-i)/1000+1e-12
                        assert 255*smooth(depth/1.25)<.5
                        for value in values:
                            assert 216.75*value(first)*smooth(depth/1.6)<.5
            neg,i,j = min(witness)
            assert [pairs,total,samples,-neg,i,j]==list(map(int,row[3:9]))
            bounds = [255*smooth(-neg/1250),216.75*smooth(-neg/1600)]
            np.testing.assert_allclose(list(map(float,row[9:])),bounds,rtol=0,atol=1e-12)
            assert max(bounds)<.5
            z = np.column_stack((-(1600+np.array([i,decoded[i]]))/1000,np.ones(2)))
            forcing = np.tile(e[j],(2,1))
            stride = step or 1
            forcing[:,2] = stride*ceil(crossing((z[:,0].max(),1.),e[j])/stride)
            y = advance(z,forcing,step)
            assert (y[:,0]<0).sum()==1
            assert not study.SURFACE.packed(y)[:,[0,2]].any()
    assert not list(rows)


if __name__=='__main__':
    check()
