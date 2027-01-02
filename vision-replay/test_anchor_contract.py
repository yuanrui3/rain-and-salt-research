"""Synthetic controls. Define the expected recipe separately from the graph."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchor_contract import Recipe, checked_inputs
from anchor_inputs import Input, audit_inputs
from test_anchor_inputs import records


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    sealed = Recipe('out', 2000, (('wide', 2000, 2001), ('main', 2000, 2000),
                                 ('later', 2200, 2200)), ('seed',),
                    (('pair', ('main', 'wide')), ('cache', ('pair', 'later')),
                     ('out', ('main', 'cache', 'seed'))))
    def graph(pair=('wide', 'main'), cache=('later', 'pair'), at=2001):
        return (Input('main', 'recorded', (), 2000, 2000),
                Input('wide', 'recorded', (), 2000, at),
                Input('later', 'recorded', (), 2200, 2200),
                Input('seed', 'fixed'), Input('pair', 'derived', pair),
                Input('cache', 'derived', cache) if cache else Input('cache', 'fixed'),
                Input('out', 'derived', ('seed', 'cache', 'main')))

    def mismatch(spec, inputs, name='out', cutoff=2000):
        report = audit_inputs(inputs, name, cutoff)
        assert report.recorded == records(inputs, name)
        try:
            checked_inputs(spec, inputs, name, cutoff)
        except ValueError:
            return report
        raise AssertionError('accepted changed evidence')

    original = checked_inputs(sealed, graph(), 'out', 2000)
    assert original.future == {'later'} and original.delayed == {'wide'}
    assert original.wait_ms == 200
    reversed_graph = tuple(replace(n, parents=n.parents[::-1]) for n in reversed(graph()))
    assert checked_inputs(sealed, reversed_graph, 'out', 2000) == original
    missing = mismatch(sealed, graph(pair=('main',)))
    assert missing.wait_ms == original.wait_ms and not missing.delayed
    hidden = mismatch(sealed, graph(cache=()))
    assert hidden.recorded == {'main'} and hidden.wait_ms == 0
    assert mismatch(sealed, graph(cache=('pair',))).wait_ms == 1
    mismatch(sealed, graph(at=2000))
    mismatch(sealed, graph() + (Input('extra', 'fixed'),))
    mismatch(sealed, graph(pair=('wide', 'main', 'seed')))
    mismatch(sealed, graph(), 'cache')
    mismatch(sealed, graph(), cutoff=2001)
    prefix = replace(sealed, derived=(('pair', ('main', 'wide')), ('cache', ('pair',)),
                                      ('out', ('main', 'cache', 'seed'))))
    before = checked_inputs(prefix, graph(cache=('pair',)), 'out', 2000)
    after = mismatch(prefix, graph(pair=('main',), cache=('pair',)))
    assert (before.wait_ms, after.wait_ms) == (1, 0)
    print('PASS declaration order, unchanged wait despite missing parent, and false timely declarations')


if __name__ == '__main__':
    check()
