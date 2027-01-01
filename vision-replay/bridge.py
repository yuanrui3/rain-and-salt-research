"""Reconstruct availability order on one demultiplexed offline segment."""
from heapq import merge
from windows import Window


def _tag(kind,stream):
    for row in stream:
        yield kind,row


def ordered(narrow,wide,models):
    # heapq.merge is stable across its inputs. A tied camera is available.
    yield from merge(_tag('narrow',narrow),_tag('wide',wide),_tag('model',models),
                     key=lambda x:x[1].logged)


def replay(narrow,wide,models,origin_ns,end_ns):
    """Yields (slot receipts, evaluator point or None). Consume through EOF for QA."""
    state=Window(origin_ns)
    for kind,row in ordered(narrow,wide,models):
        yield state.feed(kind,row)
    yield state.finish(end_ns),None
