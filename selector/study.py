"""Evaluate frozen selectors at the registered sites and all in-block offsets."""
import numpy as np
from stream import (PURE, MIXED, CAPACITY, TEXTURE, read, choose, pack_selected,
                    project, reconstruct)
from storage import pack
from verify import check_records, readers, gather, close, choose_loop, site_terms, gather_terms
from measure import reference, PHASES, evaluate
from origins import OFFSETS, X, Y
from registered import from_keys
from replay import contrast, CHANNELS, other_loss, second_target
from branch_loss import decompose

METHODS = PURE + MIXED
EPS = 1e-12


def freeze(target):
    """No replay inputs. Create bits and payloads only from sixteen keys."""
    assert target.shape==(16,128,128,4)
    keys = np.delete(target,2,axis=-1)
    a,b = (pack(keys,kind) for kind in PURE)
    flags = choose(a,b,target[...,:3])
    blobs = {name:pack_selected(a,b,m) for name,m in zip(MIXED,flags,strict=True)}
    padded = {name:blob+bytes(CAPACITY-len(blob)) for name,blob in zip(PURE,(a,b))}
    return flags, {**padded,**blobs}


def decode(flags, blobs, truth):
    """Use only the corresponding packed bytes for the scored reconstruction."""
    assert all(len(blob)==74096 for blob in blobs.values())
    assert not any(blobs['anchored'][73800:]) and not any(blobs['offset'][73896:])
    pure = [blobs[m][:73896] for m in PURE]
    a,b = readers(*pure)
    np.testing.assert_array_equal(flags, choose_loop(a,b,truth))
    decoded = {}
    for m,body,oracle in zip(PURE,pure,(a,b),strict=True):
        raw = reconstruct(body,m,128,128)
        close(raw,oracle)
        decoded[m] = raw[::2].copy()
    for m,mask in zip(MIXED,flags,strict=True):
        check_records(blobs[m],*pure,mask)
        raw = read(blobs[m])
        close(raw,gather(a,b,mask))
        decoded[m] = raw[::2].copy()
    return decoded


def target(levels,phase,u,v):
    xy = np.column_stack((X+u,Y+v))
    uv = (xy+.5)/128
    y = evaluate(np.tile(uv,(levels.size,1)),np.repeat(levels.ravel(),64),
                 phase,1.,mode='reference').reshape(-1,64,4)
    if (u,v)==(0,0):
        close(y,second_target(levels,phase))
    else:
        angles = np.random.default_rng(phase).uniform(0,2*np.pi,4)
        for i in [0,len(y)//2,len(y)-1]:
            for j in [0,7,8,63]:
                close(y[i,j],contrast.reference(uv[j],levels.ravel()[i],angles))
    return y


def score(decoded,levels,truth,u,v):
    # The same four branches and spatial sites must enter each subtraction.
    raw = from_keys(decoded[:,Y+v,X+u],levels)
    n,r,disk,clamp = project(raw)
    pred = np.concatenate((n,r[...,None]),axis=-1)
    result = []
    for section in CHANNELS.values():
        p,y = pred[...,section],truth[...,section]
        a,b = (z.reshape(-1,4,64,z.shape[-1]).transpose(0,2,1,3) for z in (p,y))
        row = decompose(a,b)
        close(row,other_loss(p,y))
        result.append(row)
    return np.array(result), (disk,clamp), pred


def old():
    rows,repairs = {},{}
    for line in (TEXTURE/'replay.txt').read_text().splitlines():
        x = line.split()
        if len(x)==7 and x[2].isdigit() and x[3] in PURE:
            step,kind,phase,method = x[:4]
            rows[int(step),int(phase),method,kind] = list(map(float,x[4:]))
        elif len(x)==5 and x[2] in PURE:
            repairs[int(x[0]),int(x[1]),x[2]] = tuple(map(int,x[3:]))
    assert len(rows)==64 and len(repairs)==32
    return rows,repairs


def comparisons(rows):
    # phases x methods x channels x (E,I,C)
    assert rows.shape==(8,4,2,3) and np.isfinite(rows).all()
    baseline = rows[:,:,0,1]
    diff = baseline[:,3] - baseline[:,2]
    wins = int((diff < -EPS).sum())
    ahead = bool(diff.mean() < -EPS and wins>=7)
    return wins, int(ahead), float(diff.mean())


def collect():
    previous,changes = old()
    weather = contrast.inputs()
    settings = [(2,u,v) for u,v in OFFSETS]+[(10,0,0)]
    scores = np.full((17,8,4,2,3),np.nan)
    repairs = np.zeros((17,8,4,2),dtype=int)
    counts = []
    for j,phase in enumerate(PHASES):
        keys = reference(phase)[::2]
        masks,blobs = freeze(keys)
        fields = decode(masks,blobs,keys[...,:3])
        sampled = masks[:,Y//4,X//4]
        counts.append([*masks.sum(axis=(1,2)), (masks[0]!=masks[1]).sum(),
                       *sampled.sum(axis=1), (sampled[0]!=sampled[1]).sum()])
        for i,(step,u,v) in enumerate(settings):
            np.testing.assert_array_equal(masks[:,(Y+v)//4,(X+u)//4],sampled)
            f = weather[step]
            assert f.shape==(512,2,2)
            y = target(f,phase,u,v)
            pure_terms = []
            for k,name in enumerate(METHODS):
                row,fix,pred = score(fields[name],f,y,u,v)
                if name in PURE:
                    pure_terms.append(site_terms(pred,y))
                    close(row,pure_terms[-1].mean(axis=0))
                else:
                    close(row,gather_terms(np.array(pure_terms),sampled[k-2]))
                if name in PURE and u==v==0:
                    for kind,r in zip(CHANNELS,row,strict=True):
                        close(r,previous[step,phase,name,kind])
                    assert fix==changes[step,phase,name]
                scores[i,j,k] = row
                repairs[i,j,k] = fix
            if np.array_equal(*sampled):
                close(scores[i,j,2],scores[i,j,3])
    assert np.isfinite(scores).all()
    return settings,np.array(counts),scores,repairs


def show(values):
    return ' '.join(f'{v:.15e}' for v in values)


def report(settings,counts,scores,repairs):
    print('method used capacity')
    for m,n in zip(METHODS,(73800,73896,74096,74096),strict=True):
        print(m,n,CAPACITY)
    print('tile level change different sampled_level sampled_change sampled_different')
    for phase,counts_row in zip(PHASES,counts,strict=True):
        print(phase,*counts_row)
    print('step u v phase method normal_E I C roughness_E I C outside clipped')
    for (step,u,v),block,fixes in zip(settings,scores,repairs,strict=True):
        for phase,tile,fix in zip(PHASES,block,fixes,strict=True):
            for m,row,errors in zip(METHODS,tile,fix,strict=True):
                print(step,u,v,phase,m,show(row.ravel()),*errors)
    for tag,block in [('primary',scores[0]),('ten',scores[-1]),
                      ('moving',scores[:16].mean(axis=0))]:
        for m,row in zip(METHODS,block.mean(axis=0),strict=True):
            print('mean',tag,m,show(row.ravel()))
        count,passes,delta = comparisons(block)
        print('decision',tag,count,passes,show([delta]))
        for mode in (2,3):
            for base in (0,1):
                print('against',tag,METHODS[mode],METHODS[base],
                      show((block[:,mode]-block[:,base]).mean(axis=0).ravel()))


if __name__=='__main__':
    report(*collect())
