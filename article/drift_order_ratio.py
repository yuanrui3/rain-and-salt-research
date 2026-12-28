"""Measure magnitude and contrast vector recovery on the known signatures."""
from drift_order_gate import signatures,read
from drift_order_power import HERE,decode,np,sha256

PLAN = 'c8b619577b19c635f26f41d6deb233871274507e280edee2246a5bb4a792aa40'


def delta(x):
    return (x[2]-x[3])-(x[0]-x[1])


def main():
    assert __debug__ and sha256((HERE/'DriftOrderRatioPlan.md').read_bytes()).hexdigest()==PLAN
    print('signature pair count bits ratio relative_vector_error failed')
    for i,(key,n) in enumerate(sorted(signatures().items())):
        x = read(key,False)
        v = delta(x)
        for b in [12,16]:
            w = delta(decode(x,b))
            ratio = np.linalg.norm(w)/np.linalg.norm(v)
            error = np.linalg.norm(w-v)/np.linalg.norm(v)
            print(i,key[0],n,b,f'{ratio:.12e}',f'{error:.12e}',int(not (.5<=ratio<=2 and error<=.5)))


if __name__=='__main__':
    main()
