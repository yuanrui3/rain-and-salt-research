"""One initial heat reconstruction followed by a full continuous replay."""
import numpy as np
from heat_material import reconstruct,verdict
from restart_score import replay,checked,analytic,event,TIMES,cell,surface,scalar_codes
from state_replay import support
from state_replay_score import material
from restart_distance import distance


def cold(h):
    events = np.array([event(-3,t) for t in TIMES])
    q = cell.advance(np.tile([h,0.],(len(TIMES),1)),events,0)
    scalar = np.array(list(analytic(h)))
    np.testing.assert_allclose(q,scalar,atol=1e-10,rtol=0)
    codes,_ = checked(q)
    np.testing.assert_array_equal(codes,[scalar_codes(*row) for row in scalar])
    return q,codes


def inputs(records):
    q = np.stack([row[0] for row in records])
    codes = np.stack([row[1] for row in records])
    g = np.array([[support(int(j)) for j in row] for row in codes[...,0]])
    cont = .85*q[...,1]*surface.smooth(np.maximum(-q[...,0],0.)/1.6)
    np.testing.assert_array_equal(np.floor(255*cont+.5),codes[...,2])
    return codes,g,{'Byte':codes[...,2]/255.,'Continuous':cont}


def differences(n,r):
    chord = np.linalg.norm(n[:2]-n[2:],axis=-1)
    rough = abs(r[:2]-r[2:])
    mask = np.any((chord>1e-10)|(rough>1e-10),axis=-1)
    fields = (n,r[...,None])
    floors = [distance(x[0],x[1])[1]/2 for x in fields]
    errors = [[distance(x[i],x[i+2])[1] for x in fields] for i in range(2)]
    return mask,floors,errors


def score(f,g,codes,byte,shared):
    answers = []
    for name in ('First','Second'):
        n,r = material(f,g,name)
        if shared:
            np.testing.assert_array_equal(n[2],n[3])
            np.testing.assert_array_equal(r[2],r[3])
        if byte:
            same = (codes[:2,:,0]==codes[2:,:,0]) & (codes[:2,:,2]==codes[2:,:,2])
            for field in (n,r):
                np.testing.assert_allclose(field[:2][same],field[2:][same],atol=1e-12,rtol=0)
        answers.append(differences(n,r))
    mask,floors,errors = answers[0]
    np.testing.assert_array_equal(mask,answers[1][0])
    for a,b in zip(answers[0][1:],answers[1][1:],strict=True):
        np.testing.assert_allclose(a,b,atol=1e-12,rtol=0)
    decisions = [verdict(pair,bound) for pair,bound in zip(zip(*errors),floors,strict=True)]
    if shared:
        assert all(label!='below' for _,label in decisions)
    return floors,errors,mask.sum(axis=1),decisions


def collect():
    refs = replay(0)[:2]
    heat = [float(row[0][0,0]) for row in refs]
    expected = {'Byte':('0.000307928','0.001721157'),'Continuous':('0.000308015','0.001721636')}
    states,rows = {},{}
    for m in (45247,256,16,1):
        decoded = [reconstruct(h,m) for h in heat]
        codes,g,signals = inputs(refs+[cold(x) for _,x in decoded])
        changes = np.count_nonzero(codes[:2]!=codes[2:],axis=1)
        for i,(j,x) in enumerate(decoded):
            states[m,i] = heat[i],j,x,changes[i,0],changes[i,2]
        for kind,f in signals.items():
            floors,err,count,dec = score(f,g,codes,kind=='Byte',m==1)
            assert tuple(f'{v:.9f}' for v in floors)==expected[kind]
            rows[m,kind] = err,count,dec
    return states,rows


def report(states,rows):
    def line(*cells):
        print('| '+' | '.join(map(str,cells))+' |')
    print('# Material replay after saving initial liquid heat\n')
    print('The [protocol](HeatMaterialPlan.md) uses the first warm hour to label each history. '
          'Heat is in millimetres of ice equivalent. The last two columns count unequal input bytes '
          'against the corresponding full-state trajectory over 721 observations.\n')
    line('Levels','First hour','Heat','Index','Decoded','Coverage','Frost')
    line('---:','---',*(['---:']*5))
    names = ('Mild','Strong')
    for (m,i),(h,j,x,c,b) in states.items():
        line(m,names[i],f'{h:.12f}',j,f'{x:.12f}',c,b)
    print('\nErrors are RMS over sites and time. Changed counts observations with either channel '
          'above the site threshold. Normal error uses chord length.\n')
    line('Levels','Frost','First hour','Normal','Roughness','Changed')
    line('---:','---','---','---:','---:','---:')
    for key,(errors,count,_) in rows.items():
        for i,(n,r) in enumerate(errors):
            line(*key,names[i],f'{n:.12f}',f'{r:.12f}',count[i])
    print('\nEach ratio divides the larger error by its [shared prediction floor](RestartMaterialResults.md). '
          'Decisions use unrounded errors.\n')
    line('Levels','Frost','Normal ratio','Decision','Roughness ratio','Decision')
    line('---:','---','---:','---','---:','---')
    for key,(_,_,((n,a),(r,b))) in rows.items():
        line(*key,f'{n:.6f}',a,f'{r:.6f}',b)
    labels = [v for _,v in rows[45247,'Byte'][2]]
    result = 'failed' if 'above' in labels else 'unresolved' if 'unresolved' in labels else 'passed'
    print(f'\nThe joint byte-frost criterion at 45,247 levels {result}. '
          'This is one constructed pair under continuous cooling. It does not test visibility, '
          'repeated reloads or performance on other weather histories. '
          'Run `python normal-geometry/heat_material_score.py`.')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    report(*collect())
