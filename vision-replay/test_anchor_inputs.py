"""Synthetic declarations only. Compare forward provenance with reverse reachability."""
from dataclasses import replace
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchor_inputs import Input, audit_inputs

H = tuple('h'+str(i) for i in range(9))
F = tuple('f'+str(i) for i in range(5))
CUTOFF = 2000


def observed(name, t, lag=0):
    return Input(name, 'recorded', (), t, t+lag)


def records(nodes, target):
    # Independently walk from the target, ignoring all unreachable nodes.
    by_name = {n.name: n for n in nodes}
    seen, todo = set(), [target]
    while todo:
        p = todo.pop()
        if p not in seen:
            seen.add(p)
            todo.extend(by_name[p].parents)
    return {p for p in seen if by_name[p].captured_ms is not None}


def example(mode):
    nodes = [observed(name, 400+i*200) for i, name in enumerate(H+F)]
    nodes.append(Input('seed', 'fixed'))
    direct = ('h8',)
    if mode == 'delayed':
        nodes[8] = observed('h8', CUTOFF, 1)
    if mode == 'wide':
        nodes[8] = Input('h8', 'derived', ('main', 'wide'))
        nodes.extend((observed('main', CUTOFF), observed('wide', CUTOFF, 1)))
        direct = ('main',)
    cache_anchors = F if mode in ('conditional', 'cached') else ()
    for i in range(9):
        nodes.append(Input('z'+str(i), 'derived', H[:i+1]+cache_anchors))
    parents = direct + ('seed',) + tuple('z'+str(i) for i in range(9))
    if mode == 'conditional':
        parents += F
    if mode in ('generated', 'rebuilt'):
        nodes.append(Input('prev', 'derived', H[:8]+('seed',)+(F if mode == 'generated' else ())))
        parents += ('prev',)
    if mode == 'motion':
        nodes.extend((observed('pose', 2001), Input('feature', 'derived', ('pose',))))
        parents += ('feature',)
    nodes.append(Input('target', 'derived', parents))
    return tuple(nodes)


def check():
    if not __debug__:
        raise RuntimeError('verification requires assertions')
    for mode in ('prefix', 'conditional', 'cached', 'generated', 'rebuilt',
                 'delayed', 'wide', 'motion'):
        nodes = example(mode)
        history, direct, future, delayed = set(H), {'h8'}, set(), set()
        if mode in ('conditional', 'cached', 'generated'):
            future.update(F)
        if mode == 'conditional':
            direct.update(F)
        if mode == 'wide':
            history = (history - {'h8'}) | {'main', 'wide'}
            direct, delayed = {'main'}, {'wide'}
        if mode == 'delayed':
            delayed = {'h8'}
        if mode == 'motion':
            future = {'pose'}
        lag = 1000 if 'f4' in future else 1 if delayed or future else 0
        report = audit_inputs(nodes, 'target', CUTOFF)
        assert report.recorded == records(nodes, 'target') == history | future
        assert report.direct == direct and report.future == future and report.delayed == delayed
        assert (report.latest_ms, report.wait_ms) == (CUTOFF+lag, lag)
        renamed = {s.name: 'id'+str(i) for i, s in enumerate(reversed(nodes))}
        def remap(names):
            return tuple(renamed[p] for p in names)
        reverse = [replace(s, name=renamed[s.name], parents=remap(s.parents))
                   for s in reversed(nodes)]
        other = audit_inputs(reverse, renamed['target'], CUTOFF)
        for field in ('direct', 'recorded', 'future', 'delayed'):
            assert set(remap(getattr(report, field))) == getattr(other, field)
        assert (other.latest_ms, other.wait_ms) == (report.latest_ms, report.wait_ms)
        if not future.intersection(F):
            changed = [observed(s.name, 9999) if s.name in F else s for s in nodes]
            assert audit_inputs(changed, 'target', CUTOFF) == report
        print(mode, 'direct late', sorted(direct & (future | delayed)),
              'future', sorted(future), 'delayed', sorted(delayed), 'wait ms', lag)
    valid = example('prefix')
    def refuse(nodes, cutoff=CUTOFF):
        try:
            audit_inputs(nodes, 'target', cutoff)
        except ValueError:
            return
        raise AssertionError('accepted invalid evidence')
    refuse(valid+valid[:1])
    refuse(valid[1:])
    refuse(valid, True)
    refuse(valid[:-1]+(Input('target', 'derived', ('seed',)),))
    refuse(valid[:-1]+(Input('target', 'derived', ('z8', 'cycle')),
                       Input('cycle', 'derived', ('target',))))
    for bad in (Input('other', 'uncertain'), Input('other', 'derived'),
                Input('other', 'fixed', ('h0',)), Input('other', 'fixed', (), 1, 1),
                Input('other', 'recorded', ('h0',), 1, 1), observed('other', 1, -1),
                observed('other', 1.0), observed('other', True), observed('other', -1)):
        refuse(valid+(bad,))
    print('PASS recorded ancestry, renaming, unused suffix and invalid declarations')


if __name__ == '__main__':
    check()
