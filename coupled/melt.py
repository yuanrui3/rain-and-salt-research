"""Post-hoc release check for the frozen pilot. No fitting or decision tuning."""
import numpy as np
from run import HERE, STATES, surface, load_model


def summarize(data):
    model = load_model()
    print('Post hoc. Both 2 s and 10 s simulate exactly zero after idling.')
    print('Each row is one branch. Count unique weather pairs separately. Threshold .20 is exploratory.')
    for split in ('test', 'longer'):
        use = data['split'] == split
        clear = ((data['fine'][use, 2] == 0) & (data['finer'][use, 2] == 0)).reshape(-1, 2)
        groups = data['group'][use][::2]
        assert clear.any()
        print(f'\n{split}: {clear.sum()} of {clear.size} branches, {clear.any(axis=1).sum()} of 128 pairs.')
        zero = np.zeros((128, 2, 2))
        target = surface(zero, groups, 'reference', model)[:, :, 1, :, 3]
        print('method     >.20 branches    >.20 pairs    max intensity    mean roughness error on all clear branches')
        for name in STATES:
            intensity = data[name][use, 1:].reshape(128, 2, 2)
            large = clear & (intensity[:, :, 1] > .2)
            rough = surface(intensity, groups, 'neural', model)[:, :, 1, :, 3]
            print(f'{name:10} {large.sum():10d} {large.any(axis=1).sum():14d} '
                  f'{intensity[:, :, 1][clear].max():17.6f} {np.abs(rough-target)[clear].mean():16.6f}')
            if name == 'stream':
                print('  IDs and first event:', [(int(groups[i]), ('wet','cold')[k]) for i,k in zip(*np.where(large))])
            if name == 'finer':
                np.testing.assert_array_equal(rough[clear], target[clear])


if __name__ == '__main__':
    with np.load(HERE.parent / 'dynamics' / 'predictions.npz', allow_pickle=False) as data:
        summarize(data)
