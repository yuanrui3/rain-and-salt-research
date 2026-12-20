"""Read only the original training prefix and verify controls before mixing flags."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'chronology'))
import study_controls as old
from predict import audit, model, study

BRANCHES = ((0,0),(1,0),(0,1),(1,1))
GROUPS = ('positive','negative','unresolved')
BASES = ('adaptive','uniform')


def labels(states):
    reference = old.interaction(states[2])
    tol = np.maximum(1e-12,abs(reference-old.interaction(states[10])))
    g = np.where(abs(reference)<=tol,0,np.sign(reference))
    assert [(g==i).sum() for i in (1,-1,0)]==[486,22,4]
    return g


def scores(y,target,groups,pred):
    losses,contrast = old.measure(y,target,pred)
    sign = np.where(abs(contrast)<=1e-12,0,np.sign(contrast))
    return np.column_stack((losses,sign!=groups)),sign


def weights(groups):
    w = np.full((len(groups),6),1/len(groups))
    w[:,-1] = 0.
    for code in (-1,1):
        pick = groups==code
        assert pick.any()
        w[pick,-1] = .5/pick.sum()
    return w


def check_archive(step,name,losses,sign,g):
    def row(report,key):
        rows = (ROOT/report).read_text('ascii').splitlines()
        return old.row(rows,key)
    avg = (weights(g)*losses).sum(axis=0)
    if name in BASES:
        code = name+'5'
        baseline = row('forecast/results.txt',f'{step} {code}')
        expected = list(map(float,baseline[3:6]))
        np.testing.assert_allclose(avg[:3],expected,rtol=0,atol=1e-9)
        prev = row('forecast/signs.txt',f'balanced {step} {code}')
        assert abs(1-avg[-1]-float(prev[3]))<1e-9
    else:
        prev = row('chronology/results.txt',f'overall {step} {name}')
        np.testing.assert_allclose([*avg[:-1],1-avg[-1]],list(map(float,prev[3:])),
                                   rtol=0,atol=1e-9)
    for label,i in zip(GROUPS,(1,-1,0),strict=True):
        use = g==i
        if name in BASES:
            data = row('forecast/signs.txt',f'{step} {code} {label}')[3:]
        else:
            data = row('chronology/results.txt',f'class {step} {name} {label}')[4:]
        assert [int((sign[use]==j).sum()) for j in (1,-1,0)]==list(map(int,data[:3]))
        np.testing.assert_allclose(losses[use,2:5].mean(0),list(map(float,data[-3:])),
                                   rtol=0,atol=1e-9)


def original(step,y,g):
    target = study.material(y,'reference')
    study.base.audit(y,target)
    target = old.interaction(target)
    full = old.forecast(step,y)
    preds = {mode:full[mode] for mode in ('Combined','Swapped')}
    w,z = study.inputs(step)
    record = audit.read(ROOT/('finer.jsonl' if step==2 else 'pairs.jsonl'))
    alternate = {}
    for mode in BASES:
        with redirect_stdout(StringIO()):
            preds[mode],ties = study.forecast(w,z,y,mode,5)
        alt,same = audit.estimate(mode+'5',*record)
        np.testing.assert_array_equal(ties,same)
        alternate[mode] = alt.reshape(y.shape)
        np.testing.assert_allclose(alternate[mode],preds[mode],rtol=0,atol=1e-8)
    for mode,pred in preds.items():
        check_archive(step,mode,*scores(y,target,g,pred),g)
    return y,target,preds,alternate,record


def explicit(record,wet,cold):
    w,z,y,order = record
    values = (np.minimum(15,np.floor(z*16))+.5)/16
    x = np.column_stack((w,values,order))
    first,second = [np.full_like(y,np.nan) for _ in range(2)]
    visits = np.zeros(len(y),int)
    for fold in range(4):
        test = np.arange(1024)//8%4==fold
        np.testing.assert_array_equal(test,np.repeat(study.FOLD==fold,2))
        assert test.sum()==256 and np.all(test[::2]==test[1::2])
        visits[test] += 1
        query = x.copy()
        wrong = test & np.tile([bool(wet),bool(cold)],512)
        query[wrong,20] *= -1
        assert np.array_equal(query[~test],x[~test])
        first[test] = model.predict(x[~test],y[~test],query[test])
        second[test] = audit.solve(query,y,~test,test)
    assert np.all(visits==1)
    return first.reshape(512,2,2),second.reshape(512,2,2)


def mixed(pack,g):
    y,target,preds,alternate,record = pack
    first,second = [],[]
    choices = (preds['Combined'],preds['Swapped'])
    for wet,cold in BRANCHES:
        joined = np.stack((choices[wet][:,0],choices[cold][:,1]),axis=1)
        query,other = explicit(record,wet,cold)
        np.testing.assert_allclose(joined,query,rtol=0,atol=1e-12)
        np.testing.assert_allclose(joined,other,rtol=0,atol=1e-8)
        first.append(joined)
        second.append(other)
    def evaluate(values,bases):
        cases = [scores(y,target,g,p) for p in values]
        refs = {m:scores(y,target,g,bases[m]) for m in BASES}
        return (np.stack([x[0] for x in cases],axis=-1),
                {m:t[0] for m,t in refs.items()},
                np.stack([x[1] for x in cases]+[refs[m][1] for m in BASES]))
    return evaluate(first,preds),evaluate(second,alternate)


def prepare():
    study.base.controls()
    model.controls()
    states = study.base.inputs()
    g = labels(states)
    packs = {s:original(s,states[s],g) for s in (2,10)}
    return g,packs
