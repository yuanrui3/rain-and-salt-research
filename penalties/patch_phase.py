"""Transfer frozen phase-100 physical representatives to other known materials."""
import numpy as np
from patch_normal import forecast,ids,fixture,load_model,MODES,family,trajectory,cover,UV,N,P,evaluate

PHASES = (100,0,142,251)


def fixed(state,event,model):
    grid = family(state)
    raw,g = forecast(state,event,grid)
    rows,y = trajectory(state,event,grid,model)
    assert np.array_equal(rows,np.r_[0,1+np.flatnonzero((raw[1:]!=raw[:-1]).any(axis=1))])
    assignments = np.zeros((2,len(rows)),int)
    for t in (0,1):
        for i,j,k in cover(y,t):
            assignments[t,i:k+1] = j
    return rows,raw[rows],g,assignments


def measure(record,phase,model):
    rows,words,g,reps = record
    levels,indices = np.unique(g,return_inverse=True)
    out = np.zeros((2,3))
    examples = [None,None]
    labels = []
    for m,mode in enumerate(MODES):
        uv = np.tile(UV,(N,1))
        f = np.repeat(np.arange(N)/255,P)
        fields = np.stack([evaluate(uv,f,phase,w,model,mode).reshape(N,P,4) for w in levels])
        packed = fields.copy()
        packed[...,:3] = (packed[...,:3]+1)*.5
        packed = np.floor(packed*255+.5).astype(np.int16)
        for minute,c in enumerate(words.T):
            if c[0]==c[-1] and (c==c[0]).all():
                continue
            v,k = np.unique(c,return_inverse=True)
            k = k.reshape(-1)
            b = packed[indices[minute]]
            label = ids(b[v])
            if label.max():
                labels.append(label[k].astype(np.uint8))
            normal = fields[indices[minute],:,:,:3]
            for t in (0,1):
                key,first = np.unique(c.astype(int)*N+c[reps[t]],return_index=True)
                a,d = divmod(key,N)
                diff = abs(b[a]-b[d])
                chord = np.linalg.norm(normal[a]-normal[d],axis=-1).max()
                r = diff[...,3].max()
                if r>out[t,0]:
                    u,j = np.where(diff[...,3]==r)
                    loc = min(zip(first[u],j))
                    x,site = loc
                    examples[t] = (m,minute+1,int(rows[x]),int(site),int(b[c[x],site,3]),int(b[c[reps[t,x]],site,3]))
                out[t] = np.maximum(out[t],[r,diff[...,:3].max(),np.degrees(2*np.arcsin(.5*chord))])
    return (ids(np.stack(labels,axis=1)) if labels else np.zeros(len(rows),int)),out,examples


def main():
    model = load_model()
    z,_,events = fixture(model)
    records = [fixed(q,e,model) for q,e in zip(z,events['cold'])]
    tags,values,examples = [],[],[]
    for p in PHASES:
        lab,scores,w = zip(*(measure(record,p,model) for record in records))
        tags.append(lab)
        values.append(np.stack(scores))
        examples.append(w)
    a = np.stack(values)
    for t in (0,1):
        flags = a[:,:,t,:2]>t
        any_error = flags.any(axis=2)
        for j,p in enumerate(PHASES):
            print(t,p,*flags[j].sum(axis=0),any_error[j].sum(),*a[j,:,t,:2].max(axis=0).astype(int),f'{a[j,:,t,2].max():.10f}')
        print('new',*((~x[0]&x[1:].any(axis=0)).sum() for x in (flags[:,:,0],any_error)))
        worst = a[1:,:,t,0].max()
        if worst>t:
            j,i = np.argwhere(a[1:,:,t,0]==worst)[0]
            print('example',PHASES[j+1],i,*examples[j+1][i][t])
    counts = []
    for i,record in enumerate(records):
        assert len(np.unique(record[1],axis=0))==len(record[0])
        counts.append((len(set(tags[0][i])),len(set(zip(*(r[i] for r in tags)))),len(record[0])))
    assert all(x<=y<=z for x,y,z in counts)
    widths = [(x-1).bit_length() for x,y,z in counts]
    for name,col in zip(('source','all','frost'),zip(*counts)):
        bits = [(x-1).bit_length() for x in col]
        print(name,min(col),np.median(col),max(col),max(bits),sum(a>b[0] for a,b in zip(col,counts)),sum(a>b for a,b in zip(bits,widths)))
    print('remaining',sum(y<z for x,y,z in counts))


if __name__=='__main__':
    main()
