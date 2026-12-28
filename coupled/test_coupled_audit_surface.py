"""Original implementation, keyed pairing, integer dual certificates and small oracles."""
from itertools import permutations
from contextlib import redirect_stdout
from io import StringIO
from fractions import Fraction as F
from coupled_audit_surface import HERE,ROOT,cross,scale,optimize,main,np
import run

def witness(cost):
    assignment,price=optimize(cost)
    assert sorted(assignment)==[j for j in range(4) for _ in range(len(cost)//4)]
    dual=[]
    for row,surface in zip(cost,assignment,strict=True):
        potential=min(v-p for v,p in zip(row,price,strict=True))
        assert all(potential+price[j]<=row[j] for j in range(4))
        assert potential+price[surface]==row[surface]
        dual.append(potential)
    total=sum(cost[i][j] for i,j in enumerate(assignment))
    assert total==sum(dual)+len(cost)//4*sum(price)
    return total

def small():
    triple=[[0,-1,3,3],[3,0,-1,3],[-1,3,0,3],[3,3,3,0]]
    assert all(triple[i][j]+triple[j][i]>0 for i,j in permutations(range(4),2))
    assert witness(triple)==-3
    rng=np.random.default_rng(1742)
    for n in [4,8]:
        options=set(permutations([i%4 for i in range(n)]))
        for cost in [[[2]*4 for _ in range(n)]]+[rng.integers(-3,4,(n,4)).tolist() for _ in range(6)]:
            for sign in (-1,1):
                rows=[[sign*x for x in row] for row in cost]
                assert witness(rows)==min(sum(row[i] for row,i in zip(rows,p,strict=True)) for p in options)

def original(data,split):
    sel=data['split']==split
    labels=data['group'][sel]
    assert np.array_equal(labels[::2],labels[1::2])
    ids=np.tile(np.arange(4),128)
    def field(state,mode):
        z=data[state][sel][:,1:].reshape(128,2,2)
        return run.surface(z.repeat(4,axis=0),ids,mode,weights)
    weights=run.load_model()
    truth=field('finer','reference')
    def error(name,appearance='neural'):
        return run.errors(field(name,appearance),truth).reshape(128,4,4)
    return np.stack([error('stream')-error('coarse'),error('finer')-error('finer','procedural')]).transpose(0,3,1,2)

assert __debug__
small()
with redirect_stdout(StringIO()) as output:
    main()
assert output.getvalue()==(HERE/'coupled-audit-surface.txt').read_text()
archive=iter(output.getvalue().splitlines()[1:])
old=iter([line.split()[-3] for line in (HERE/'results.txt').read_text().splitlines() if line.startswith('  ') and '[' in line])
with np.load(ROOT/'dynamics/predictions.npz',allow_pickle=False) as raw:
    data=dict(raw)
for split,start in [('test',512),('longer',640)]:
    matrix=cross(data,np.arange(start,start+128))
    alternate=original(data,split)
    np.testing.assert_allclose(matrix,alternate,rtol=0,atol=1e-12)
    for j,label in enumerate(['state','material']):
        for k,name in enumerate(['rough','normal','order','action']):
            lines=next(archive).split()
            assert lines[:3]==[split,label,name]
            costs=matrix[j,k]
            rows,unit=scale(costs)
            assert all(F(float(x))==F(y,unit) for x,y in zip(costs.flat,(v for r in rows for v in r),strict=True))
            home=np.mean(alternate[j,k,np.arange(128),np.arange(128)%4])
            assert f'{home:+.7f}'==next(old)
            lo=witness(rows)/(128*unit)
            hi=-witness([[-v for v in row] for row in rows])/(128*unit)
            checks=(home,alternate[j,k].mean(),lo,hi,costs.min(1).mean(),costs.max(1).mean())
            np.testing.assert_allclose(checks,list(map(float,lines[3:9])),atol=1e-12,rtol=0)
            assert int(lines[9])==int(lo<0<hi)
            assert int(lines[10])==int(lo==0 or hi==0)
assert next(archive,None) is next(old,None) is None
