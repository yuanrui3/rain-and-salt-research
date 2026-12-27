"""Common range and peak-error sensitivity."""
from itertools import product
import numpy as np
from pair_storage import PAIRED, WIDTHS, restore, metrics
from score import observations


def main():
    fields = [a for _,_,a,_ in observations()]
    print('scale method b c bits angle endpoint_rms relative_drift')
    for scale in (.125,.075):
        for name in (*PAIRED,'xy','slope'):
            table = []
            for b,c in (product(WIDTHS,repeat=2) if name in PAIRED else zip(WIDTHS,WIDTHS)):
                size = 2*(b+c)
                angle,error,relative = np.max([metrics(x,restore(x,name,b,c,scale)) for x in fields],axis=0)
                print(scale,name,b,c,size,f'{angle:.10f}',f'{error:.12f}',f'{relative:.10f}')
                table.append((size,b,c,angle,relative))
            for limit in (.01,.001):
                ok = [(s,b,c) for s,b,c,a,r in table if a<=limit and r<=.1]
                least = min(ok)[0] if ok else None
                print('summary',scale,name,limit,len(ok),least,*(f'{b}/{c}' for s,b,c in ok if s==least))


if __name__=='__main__':
    main()
