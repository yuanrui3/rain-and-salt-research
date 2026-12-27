"""One-time export of the initial roughness solution in training order."""
import math
from storm_score import cases,archive,errors,optimize


def main():
    (_,a,b,c),=cases([(18038,1,'both')])
    _,_,w,_=optimize(errors(a,c),errors(b,c),archive()[0]['rough'])
    assert len(w)==164 and min(w)>=0 and max(w)<=1
    print('pair binary64 byte')
    for j,v in enumerate(w):
        print(j,float(v).hex(),math.floor(255*v+.5))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
