"""Recompute the comparison table from the original four matched outputs."""
from pathlib import Path
from patch_drift import read,np


def table():
    pred,target = read()
    lines = []
    for name,label in [('ice_order','Ice thickness'),('rough_order','Roughness'),('normal_order','Surface normal')]:
        ref = target[name]
        def metrics(arm):
            raw = pred[arm][name]
            levels = raw.reshape(164,2,2,*raw.shape[-2:])
            diff = levels[:,:,0]-levels[:,:,1]
            delta = diff[:,1]-diff[:,0]
            error = diff-(ref[:,0]-ref[:,1])[:,None]
            return np.array([np.sqrt(np.mean(np.sum(delta**2,axis=-1))),
                             np.linalg.norm(error,axis=-1).mean(),
                             np.linalg.norm(levels-ref[:,None],axis=-1).mean()])
        low,high = metrics('main'),metrics('both')
        assert low.min()>0
        changes = 100*(high-low)/low
        row = [f'{x:+.2f}%'.replace('-','−') for x in changes]
        lines.append('| '+label+' | '+' | '.join(row)+' |')
    return lines


def check(text,rows):
    block = text.split('### Which quantity improved?')[1].split('### Where does the discrepancy begin?')[0]
    assert [s for s in block.splitlines() if s.startswith('|')][2:]==rows
    for term in ('Contrast drift | Contrast error | Endpoint error','lower-penalty score',
                 'RMS change in contrast','Euclidean distance for normals',
                 'Endpoint error scores the two histories separately'):
        assert term in block
    last = text.split('## 5. Implications and limits')[1]
    titles = [s[4:] for s in last.splitlines() if s.startswith('### ')]
    assert titles==['Where did the error enter?', 'What can a reading tell us about an action?',
                    'Which sites and coverage values enter the score?',
                    'What reaches the reflected light?', 'How long can a difference stay hidden?',
                    'Scope of the evidence']
    assert 'synthetic and previously inspected' in last and 'image or observer study' in last


if __name__=='__main__':
    text = (Path(__file__).resolve().parents[1]/'article/ShortPaper.md').read_text()
    rows = table()
    check(text,rows)
    for old in ('−3.58%','+6.25%','+0.08%','lower-penalty score','### Scope of the evidence'):
        try:
            check(text.replace(old,'?'),rows)
        except AssertionError:
            continue
        raise AssertionError(old)
