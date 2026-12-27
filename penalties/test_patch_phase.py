"""Independent scalar field tables and partitions for every target phase."""
from pathlib import Path
from statistics import median
import numpy as np
from test_patch_normal import scalar,path,smooth
from patch_phase import fixture,load_model,fixed,measure,PHASES,MODES,N,P,family,trajectory


def inputs(q,e,model):
    rows,words,g,reps = fixed(q,e,model)
    grid = family(q)
    w = (grid-grid[0])/(grid[-1]-grid[0]) if len(grid)>1 else grid*0
    lo,hi = (list(path((q[0],r),e,False)) for r in (grid[0],grid[-1]))
    boundaries = {0}
    for t,((h,a),(k,b)) in enumerate(zip(lo,hi)):
        assert h==k and abs(smooth((int(.5+255*smooth(-h/1.25))/255-.04)/.9)-g[t])<1e-12
        code = np.trunc(.5+216.75*smooth(-h/1.6)*(a+w*(b-a)))
        boundaries.update(1+np.flatnonzero(np.diff(code)))
        assert np.array_equal(words[:,t],code[rows])
    assert list(rows)==sorted(boundaries)
    _,y = trajectory(q,e,grid,model)
    for tol in range(2):
        i = 0
        while i<len(y):
            j = i
            while tol>0 and j+1<len(y) and (y[j+1]-y[i]).max()<=tol:
                j += 1
            k = j
            while k+1<len(y) and (y[k+1]-y[j]).max()<=tol:
                k += 1
            assert (reps[tol,i:k+1]==j).all()
            i = k+1
    return rows,words,g,reps


def alternate(record,bases):
    rows,words,g,reps = record
    scores = np.zeros((2,3))
    examples = [None,None]
    tags = []
    for m,base in enumerate(bases):
        for t,c in enumerate(words.T):
            distinct,idx = np.unique(c,return_inverse=True)
            idx = idx.reshape(-1)
            if len(distinct)==1:
                continue
            value = g[t]*base[distinct]
            v = np.ones_like(value)
            v[:,:,:2] = .14*value[:,:,:2]
            v /= np.sqrt((v*v).sum(axis=-1,keepdims=True))
            rough = np.trunc(.5+255*(.09+.42*g[t]*distinct[:,None]/255+.16*value[:,:,2])).astype(int)
            normal = np.trunc(128+127.5*v).astype(int)
            data = [a.tobytes()+b.tobytes() for a,b in zip(rough,normal)]
            book = {x:i for i,x in enumerate(dict.fromkeys(data))}
            if len(book)>1:
                tags.append(np.array([book[x] for x in data],dtype=np.uint8)[idx])
            for tol,assign in enumerate(reps):
                seen = np.zeros((len(data),len(data)),bool)
                seen[idx,idx[assign]] = True
                a,b = np.where(seen)
                n1,n2 = v[a],v[b]
                angle = np.degrees(np.arctan2(np.linalg.norm(np.cross(n1,n2),axis=-1),(n1*n2).sum(axis=-1)))
                peak = abs(rough[a]-rough[b]).max()
                if peak>scores[tol,0]:
                    i,j = np.argwhere(abs(rough[idx]-rough[idx[assign]])==peak)[0]
                    examples[tol] = (m,t+1,rows[i],j,rough[idx[i],j],rough[idx[assign[i]],j])
                scores[tol] = np.maximum(scores[tol],[peak,abs(normal[a]-normal[b]).max(),angle.max()])
    keys = list(map(bytes,np.stack(tags,axis=1))) if tags else [b'']*len(rows)
    book = dict(zip(keys,range(len(keys))))
    return [book[x] for x in keys],scores,examples


def compare():
    model = load_model()
    z,_,events = fixture(model)
    batch = [inputs(q,e,model) for q,e in zip(z,events['cold'])]
    records = []
    for p in PHASES:
        bases = [scalar(model,m,p) for m in MODES]
        results = []
        for record in batch:
            key,stats,examples = alternate(record,bases)
            label,score,witness = measure(record,p,model)
            assert len(set(key))==len(set(label))==len(set(zip(label,key)))
            np.testing.assert_allclose(stats,score,atol=1e-9,rtol=0)
            assert examples==witness
            results.append((key,stats,examples))
        records.append(results)
    lines = iter(Path(__file__).with_name('patch-phase.txt').read_text().splitlines())
    for tol in range(2):
        rough,joint = [],[]
        best = (tol,None)
        for p,results in zip(PHASES,records):
            r,n = set(),set()
            for i,(_,stats,ex) in enumerate(results):
                if stats[tol,0]>tol:
                    r.add(i)
                if stats[tol,1]>tol:
                    n.add(i)
                if p!=100 and stats[tol,0]>best[0]:
                    best = stats[tol,0],(p,i,*ex[tol])
            rough.append(r)
            joint.append(r|n)
            row = next(lines).split()
            assert list(map(int,row[:5]))==[tol,p,len(r),len(n),len(r|n)]
            np.testing.assert_allclose(list(map(float,row[5:])),np.max([v[tol] for _,v,_ in results],axis=0),atol=1e-9,rtol=0)
        assert list(map(int,next(lines).split()[1:]))==[len(set.union(*s[1:])-s[0]) for s in (rough,joint)]
        if best[1]:
            assert tuple(map(int,next(lines).split()[1:]))==best[1]
    orig = [len(set(a[0])) for a in records[0]]
    pooled = [len(set(zip(*(phase[i][0] for phase in records)))) for i in range(len(batch))]
    frost = [len(set(map(bytes,r[1]))) for r in batch]
    for vec in (orig,pooled,frost):
        bits = np.ceil(np.log2(vec))
        assert list(map(float,next(lines).split()[1:]))==[min(vec),median(vec),max(vec),max(bits),
            sum(x>y for x,y in zip(vec,orig)),sum(bits>np.ceil(np.log2(orig)))]
    assert int(next(lines).split()[1])==sum(x<y for x,y in zip(pooled,frost))
    assert not list(lines)


if __name__=='__main__':
    compare()
