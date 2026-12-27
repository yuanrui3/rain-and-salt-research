"""Visibility under a fixed ring at two schedules, PanelLossPlan.md."""
from pathlib import Path
import numpy as np
from panel_quant import panels, contrast, decode
from score import observations


def summary(target, pred):
    size = np.linalg.norm(target,axis=-1)
    visible = (pred != 0).any(axis=-1)
    present = size > 1e-12
    lost = present & ~visible
    retained = present & visible
    for name,mask in [('lost',lost),('retained',retained)]:
        values = size[mask]
        print(name,values.size,f'{np.median(values):.9f}',f'{values.max():.9f}')
    print('length',f'{(size[lost]**2).sum()/(size**2).sum():.9f}',
          (size[lost]>1/255).sum(),((size>0)&~present).sum(),(visible&~present).sum())
    both = present.all(axis=1)
    one = both & (visible.sum(axis=1)==1)
    same = (target[:,0]==target[:,1]).all(axis=-1)
    print('visibility',both.sum(),(one&visible[:,0]).sum(),(one&visible[:,1]).sum(),
          (one&(size>1/255).all(axis=1)).sum(),(one&same).sum())
    def energy(x):
        return ((x[:,0]-x[:,1])**2).sum(axis=-1)
    raw,obs = energy(target),energy(pred)
    assert raw.size==obs.size==2624
    print('drift',f'{np.sqrt(raw.mean()):.9f}',f'{np.sqrt(obs.mean()):.9f}',
          f'{obs[one].sum()/obs.sum():.9f}')
    return lost.sum()


def main():
    report = Path(__file__).with_name('panel-quant.txt').read_text().splitlines()
    ring = panels()['ring']
    for arm,frost,field,_ in observations():
        print(arm,frost)
        data = np.rint(255*np.maximum(0,field @ ring.T))
        pred,_ = decode('ring',ring,contrast(data)/255)
        lost = summary(contrast(field),pred)
        check = [row.split()[-1] for row in report if row.startswith(f'{arm} {frost} ring ')]
        assert check == [str(lost)]


if __name__ == '__main__':
    main()
