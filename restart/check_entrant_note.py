from pathlib import Path
import entrant as e
import numpy as np

def verify(text,fields):
    stats={k:e.measure(v) for k,v in fields.items()}
    truth=stats['reference'][0]
    truth_delta=truth[1]-truth[0]
    names={'reference':'Analytic','neural':'Network','frozen':'Frozen network','table':'Table'}
    for mode,name in names.items():
        d,r,s=stats[mode]
        delta=d[1]-d[0]
        counts=e.sign(delta)
        assert (counts==(1 if mode=='frozen' else e.sign(truth_delta))).all()
        assert (e.sign(s[1]-s[0])==(0 if mode=='frozen' else counts)).all()
        assert (e.sign(r[1]-r[0])==(0 if mode=='frozen' else -1)).all()
        endpoint=np.mean([np.linalg.norm(x[:3]-y[:3]) for x,y in zip(fields[mode].reshape(-1,4),fields['reference'].reshape(-1,4))])
        err=np.mean(np.abs(delta-truth_delta))
        def fmt(x):return f'{x:.6f}' if x else '0'
        values=[name,fmt(d[0].mean()),fmt(d[1].mean()),f'{sum(counts==1)} / {sum(counts==-1)}',fmt(endpoint),fmt(err)]
        assert '| '+' | '.join(values)+' |' in text
        if mode!='frozen':
            assert f'{r[0].mean():.6f} to {r[1].mean():.6f}' in text
    assert abs(stats['neural'][0,1].mean()-truth[1].mean())<abs(stats['table'][0,1].mean()-truth[1].mean())
    assert 'No observed site flips.' in text and 'does not assert a realizable phase' in text

if __name__=='__main__':
    text=Path(__file__).with_name('Entrant.md').read_text()
    fields=e.get()
    verify(text,fields)
    for marker in ['11 / 8','0.000405','0.004228','0.224881','No observed site flips.','does not assert a realizable phase']:
        try:verify(text.replace(marker,'changed'),fields)
        except AssertionError:continue
        raise AssertionError(marker)
    print('PASS four material rows, directions, roughness pairs and six mutations')
