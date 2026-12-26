"""Finite horizon count for shared words and a final one-sided action."""
from itertools import accumulate
from action_probe import depths
from horizon import refine
from shaded_window import differences, prefix_count, word_count


def symbols(edges,states):
    if len(states)!=len(edges)+1:
        raise ValueError('Need a state on either end of each edge')
    ids = {}
    return tuple(0 if not e and a==b else ids.setdefault((a,e,b),len(ids)+1)
                 for a,e,b in zip(states,edges,states[1:]))


def count(table,h,check=False):
    if len(table)<2 or type(h) is not int or h<0:
        raise ValueError('Need two or more states and a nonnegative integer depth')
    edges = differences(table)
    for i,states in enumerate(depths(table)):
        if i==h or len(set(states))==len(table):
            break
        edges = refine(edges)
    # Refinement can end early only for a constant or fully separated table.
    # Either way further edge changes cannot split another map class.
    seq = symbols(edges,states)
    values = tuple(accumulate(seq,initial=0))
    total = prefix_count(values)
    if check:
        assert total==word_count(values)
    return total-1+len(set(states))
