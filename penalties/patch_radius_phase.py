"""Keep original phase-100 identities while evaluating a different target phase."""
from collections import Counter, defaultdict
from unittest.mock import patch
import numpy as np
import patch_radius as study
import patch_refinement as old_labels


def measure(z, event, source, target, phase, model):
    a, b, _ = study.endpoints(z, event)
    _, codes = study.sweep(a, b)
    _, gate = study.forecast(z, event, study.family(z))
    evaluate = study.evaluate
    calls = []

    def other(uv, frost, original, mask, net, mode):
        assert original == 100 and mode == target
        calls.append(phase)
        return evaluate(uv, frost, phase, mask, net, mode)

    # Only the target lookup is rebound. The identity code has its own binding.
    with patch.object(study, 'evaluate', other):
        assert old_labels.evaluate is evaluate
        result = study.radii(codes, gate, source, target, model)
    assert len(calls) == int((codes[0] != codes[-1]).sum())
    return result


def main():
    model = study.load_model()
    starts, _, events = study.fixture(model)
    print('phase old channel classes diameter radius first over1_radius over1_first families')
    for phase in (100, 0, 142, 251):
        for source, target in [('reference', 'neural'), ('neural', 'reference')]:
            counts = defaultdict(Counter)
            failed = Counter()
            for z, e in zip(starts, events['cold'], strict=True):
                result = measure(z, e, source, target, phase, model)
                for ch, pairs in zip(('rough', 'normal', 'joint'), result, strict=True):
                    counts[ch].update(map(tuple, pairs))
                    failed[ch] += int(((pairs[:, 0] > 2) | (pairs[:, 1] > 1)).any())
            for ch, hist in counts.items():
                dmax = max(d for d, f in hist)
                print(phase, source, ch, sum(hist.values()), dmax, (dmax+1)//2,
                      max(f for d, f in hist), sum(n for (d, f), n in hist.items() if d > 2),
                      sum(n for (d, f), n in hist.items() if f > 1), failed[ch], flush=True)


if __name__ == '__main__':
    main()
