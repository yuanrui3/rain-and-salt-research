"""Registered texture response comparison. No archived states loaded on import."""
from pathlib import Path
import numpy as np
from response_loss import measure,expanded,verify

EPS = 1e-12
STEPS = (2,10)
CHANNELS = ('normal','roughness')
ENCODINGS = ('full','offset')
TILES = tuple(range(72814,72822))


def close(x,y):
    np.testing.assert_allclose(x,y,atol=EPS,rtol=0,equal_nan=False)


def signs(x):
    return tuple(int(z>EPS)-int(z< -EPS) for z in x)


def archive(text):
    # Validate the existing export first, then index just the requested controls.
    from check_replay import parse
    parse(text.splitlines())
    baseline,repairs = {},{}
    for line in text.splitlines():
        row = line.split()
        if len(row)==7 and row[3] in ENCODINGS:
            step,channel,phase,name = row[:4]
            tag = int(phase) if phase!='mean' else phase
            baseline[int(step),channel,tag,name] = tuple(map(float,row[4:6]))
        if len(row)==5 and row[2] in ENCODINGS:
            repairs[int(row[0]),int(row[1]),row[2]] = tuple(map(int,row[3:]))
    assert len(baseline)==72 and len(repairs)==32
    return baseline,repairs


def independent_layout(field,nights,sites):
    # Select each arm explicitly. The primary reader uses the prior reshape.
    assert field.shape[:2]==(nights*4,sites)
    return np.stack([field[0::4],field[1::4],field[2::4],field[3::4]],axis=2)


def verify_inputs(f,interaction):
    assert f.shape==(512,2,2) and np.isfinite(f).all() and f.min()>=0 and f.max()<=1
    flat = f.reshape(-1)
    for j in range(4):
        np.testing.assert_array_equal(flat[j::4],f[:,j//2,j%2])
    close(interaction(f),f.reshape(-1,4)@np.array([-1.,1.,1.,-1.]))


def match_arms(lines,f):
    # The interaction alone survives a simultaneous order and action swap.
    # Match the labeled raw arm values separately before scoring a material.
    from json import loads
    cursor = iter(lines)
    for i in range(512):
        for order in (0,1):
            rec = loads(next(cursor))
            assert rec[:2]==[i,'train']
            a,b,_ = rec[3]
            assert (a[5]>0 and b[5]==0) if order==0 else (a[5]==0 and b[5]>0)
            arrival,park,idle = rec[4][0]
            assert (f[i,order,0],f[i,order,1])==(park,idle)


def collect():
    import replay as old
    baseline,repairs = archive(Path(__file__).with_name('replay.txt').read_text())
    assert tuple(old.PHASES)==TILES and tuple(old.CHANNELS)==CHANNELS
    forecasts = old.contrast.inputs()
    old.contrast.controls()
    return run_cases(old,Path(__file__).resolve().parents[1],forecasts,baseline,repairs)


def run_cases(old,root,forecasts,baseline,repairs):
    primary,secondary = {},{}
    for step in STEPS:
        f = forecasts[step]
        verify_inputs(f,old.contrast.interaction)
        name = {2:'finer.jsonl',10:'pairs.jsonl'}[step]
        with (root/name).open() as lines:
            match_arms(lines,f)
        for phase in TILES:
            keys = old.reference(phase)[::2][...,[0,1,3]]
            close(old.take(keys),old.second_target(np.arange(16)/15,phase)[...,[0,1,3]])
            meta,blobs = old.encode_set(phase,keys)
            target,second = old.target(f,phase),old.second_target(f,phase)
            close(target,second)
            assert target.shape==second.shape==(512*4,64,4)
            outputs = old.predictions(phase,keys,meta,blobs,f)
            for key,(a,b) in score_tile(step,phase,target,second,outputs,repairs,old).items():
                assert key not in primary
                primary[key],secondary[key] = a,b
    return summarize(primary,secondary,baseline)


def score_tile(step,phase,target,second,outputs,repairs,old):
    result = {}
    for name,(first,other,counts) in outputs:
        if name not in ENCODINGS:
            continue
        assert tuple(counts)==repairs[step,phase,name]
        assert first.shape==other.shape==target.shape==second.shape
        for channel,sl in old.CHANNELS.items():
            key = step,channel,phase,name
            assert key not in result
            a = measure(old.branch(first[...,sl]),old.branch(target[...,sl]))
            b = expanded(independent_layout(other[...,sl],512,64),
                         independent_layout(second[...,sl],512,64))
            verify(a,b)
            result[key] = a,b
    assert len(result)==4
    return result


def summarize(primary,secondary,baseline):
    assert len(primary)==len(secondary)==64 and len(baseline)==72
    results = {}
    for step in STEPS:
        for channel in CHANNELS:
            rows = {}
            for method in ENCODINGS:
                keys = [(step,channel,tile,method) for tile in TILES]
                first = np.stack([primary[k] for k in keys])
                second = np.stack([secondary[k] for k in keys])
                for tile,x,y in zip((*TILES,'mean'),[*first,first.mean(0)],
                                    [*second,second.mean(0)],strict=True):
                    verify(x,y)
                    for z in (x,y):
                        close(z[:2],baseline[step,channel,tile,method])
                    rows[tile,method] = x,y
            for tile in (*TILES,'mean'):
                left,right = (rows[tile,method] for method in ENCODINGS)
                x,y = right[0]-left[0],right[1]-left[1]
                close(x,y)
                assert signs(x)==signs(y)
                rows[tile,'difference'] = x,y
            results[step,channel] = {k:v[0] for k,v in rows.items()}
    return results
