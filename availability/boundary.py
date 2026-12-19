"""Intervene on excluded targets at the original forecast interface."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'chronology'))
import predict

MODES = ('Weather', 'Flag', 'WeatherFlag', 'WeatherFrost', 'Combined')
FOLD = np.array([(i // 4) % 4 for i in range(512)])


def fixture():
    rng = np.random.default_rng(19028)
    weather = rng.uniform(.1, .9, (512, 19))
    weather[:, 8] *= -1
    weather[:, 12] = 0.
    arrival = rng.uniform(0., 1., (512, 2))
    labels = rng.uniform(.2, .8, (512, 2, 2))
    return weather, arrival, labels


def write(folder, weather, arrival, labels):
    with (folder/'finer.jsonl').open('w') as stream:
        for i, row in enumerate(weather.tolist()):
            wet, cold, common = row[1:7], row[7:13], row[13:]
            for j, ordered in enumerate(([wet, cold], [cold, wet])):
                state = [float(arrival[i, j]), *labels[i, j].tolist()]
                print(json.dumps([i, 'train', row[0], [*ordered, common], [state]]), file=stream)


def expected(weather, arrival, labels, mode, fold):
    # Construct from original arrays without calling the encoder or file reader.
    x = np.zeros((512, 2, 21))
    if mode != 'Flag':
        x[:, :, :19] = weather[:, None]
    if mode in ('Combined', 'WeatherFrost'):
        x[:, :, 19] = (np.floor(16*arrival)+.5)/16
    if mode in ('Flag', 'Combined', 'WeatherFlag'):
        x[:, :, 20] = [1., -1.]
    test = FOLD == fold
    query = x[test]
    if mode == 'Combined':
        flip = query.copy()
        flip[:, :, 20] *= -1
        query = np.vstack((query, flip))
    return x[~test].reshape(-1, 21), labels[~test].reshape(-1, 2), query.reshape(-1, 21)


def compare(actual, required):
    for a, b in zip(actual, required, strict=True):
        np.testing.assert_array_equal(a, b)


def observe(folder, weather, arrival, labels):
    write(folder, weather, arrival, labels)
    calls = {}
    solve = predict.model.predict

    def record(x, y, q):
        key = MODES[len(calls)//4], len(calls)%4
        calls[key] = x.copy(), y.copy(), q.copy()
        compare(calls[key], expected(weather, arrival, labels, *key))
        return solve(x, y, q)

    with patch.object(predict, 'HERE', folder/'chronology'), \
            patch.object(predict.study, 'ROOT', folder), patch.object(predict.model, 'predict', record):
        outputs = predict.forecast(2, labels.copy())
    assert set(outputs) == {*MODES, 'Swapped'} and len(calls) == 20
    return calls, outputs


def run():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    weather, arrival, labels = fixture()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        original, prediction = observe(folder, weather, arrival, labels)
        for f in range(4):
            test = FOLD == f
            changed = labels.copy()
            changed[test] = 0.
            calls, output = observe(folder, weather, arrival, changed)
            same, different = 0, 0
            for key, values in calls.items():
                if key[1] == f:
                    compare(values, original[key])
                    same += 1
                else:
                    assert np.count_nonzero(values[1] != original[key][1]) == 128*2*2
                    different += 1
            for mode in prediction:
                diff = abs(prediction[mode]-output[mode])
                assert np.isfinite(diff).all() and diff[test].max() <= 1e-10
                assert diff[~test].max() > 1e-10
            print('fold', f, 'unchanged_calls', same, 'changed_training_targets', different,
                  'stable_outputs', len(output), 'responsive_elsewhere', len(output))

    required = original['Combined', 0]
    for index in (1, 2):
        bad = [x.copy() for x in required]
        if index == 1:
            bad[1][0] = labels[0, 0]
        else:
            bad[2][0, 20] *= -1
        try:
            compare(bad, required)
        except AssertionError:
            continue
        raise AssertionError('Missed corruption')
    print('PASS 100 reconstructed calls, 24 excluded comparisons and two rejected corruptions')


if __name__ == '__main__':
    run()
