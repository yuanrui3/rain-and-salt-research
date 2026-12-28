from test_foot_boundary_phase import HERE,out,sign

doc=(HERE/'BoundaryPhase.md').read_text()
for name,values in out.items():
    first=[k for x,y,k in values if sign(x)>0 and sign(y)<0]
    second=sum(sign(x)<0 and sign(y)>0 for x,y,k in values)
    label='Roughness' if name=='rough' else 'Normal distance'
    cols=[label]
    for v in list(zip(*values))[:2]:
        cols.append(f'{min(v):+.8f} to {max(v):+.8f}'.replace('-','−'))
    assert '| '+' | '.join(cols+list(map(str,[len(first),second,first.count(0)])))+' |' in doc
