"""Site breakdown of the prescribed analytic, Commit, Early comparison."""
import numpy as np
from pole_score import branch,local,number


def rows():
    from trace import inputs,contact
    maps = {t:n.copy() for t,m,n in inputs() if m=='analytic'}
    source = np.stack([maps[t] for t in (2,3,8,14)])
    records = [branch(source[:,j],'Commit') for j in (0,1)]
    raw,after,mask = [np.stack([r[k][2] for r in records]) for k in (2,3,4)]
    a,c = local(source[2],raw)
    b,d = local(source[2],after)
    yield 'index x y flags endpoint_raw endpoint_corrected response_raw response_corrected'
    for i,(x,y) in enumerate(contact.ref.POINTS):
        bits = int(mask[0,i])+2*int(mask[1,i])
        yield f'{i} {x} {y} {bits} '+' '.join(number(v[i]) for v in (a,b,c,d))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(*rows(),sep='\n')
