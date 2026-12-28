"""Common cooling from two saved states, with an independent contrast formula."""
from math import log
import numpy as np
from heat_alignment import advance,event,replay,check,T,S


def continue_both(initial,times,implicit):
    z = np.tile(initial,(len(times),1))
    weather = event(z,1)
    weather[:,2] = np.repeat(times*T,4)
    out = advance(z,weather,2*T if implicit else 0.)
    ice = np.maximum(-out[:,0],0).reshape(-1,2,2)
    return ice[:,:,0]-ice[:,:,1]


def main():
    times = np.array([0,.5,log(5/3),log(17/9),2/3,.75,8/9,1,2])
    u = np.r_[times,np.linspace(0,2,201)]
    exact_start = np.column_stack([S*np.array([0.,2/3,0.,8/9]),np.zeros(4)])
    # Preserve rime for a second run with directly composed states.
    source = np.column_stack([S*np.array([1.,3.]),np.zeros(2)])
    saves = []
    for mode,seconds in [('split',T),('collapsed',2*T)]:
        cold = advance(source,event(source,2),seconds)
        thaw = advance(cold,event(cold,.5,True),seconds)
        check(thaw[:,0],replay(mode,-3)[-1][-1][:2])
        saves.append(thaw)
    actual = np.vstack(saves)
    check(actual[:,0],exact_start[:,0])
    print('law u split_contrast collapsed_contrast collapsed_minus_split in_units_of_S')
    for implicit in (False,True):
        a,b = (2/3,8/9) if implicit else (log(5/3),log(17/9))
        values = continue_both(actual,u,implicit)
        check(values,continue_both(exact_start,u,implicit))
        check(values,S*np.minimum(u[:,None],[a,b]))
        delta = values[:,1]-values[:,0]
        check(delta,S*np.clip(u-a,0,b-a))
        for t,(x,y),d in zip(times,values,delta):
            print('implicit' if implicit else 'continuous',f'{t:.9f}',
                  *[f'{v/S:.9f}' if abs(v)>1e-10 else '0.000000000' for v in (x,y,d)])


if __name__=='__main__':
    main()
