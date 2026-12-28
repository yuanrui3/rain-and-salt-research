"""Export paired synthetic costs only, sorted as in the original calculation."""
from contextlib import redirect_stdout
from io import StringIO
from sweep_folds import contrasts


def archive():
    stream = StringIO()
    with redirect_stdout(stream):
        cells = list(contrasts())
    assert stream.getvalue().strip()=='pairs 164 folds 45 42 39 38 scalar endpoints 20'
    yield 'input control metric pair fold FF RR FR RF'
    for p,a,m,x,folds,_,_,_ in cells:
        for i,(k,row) in enumerate(zip(folds,x,strict=True)):
            yield ' '.join([p,a,m,str(i),str(k),*(float(v).hex() for v in row)])


if __name__=='__main__':
    print(*archive(),sep='\n')
