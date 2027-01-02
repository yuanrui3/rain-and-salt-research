"""Secondary offline summaries retaining alarm order and pairing within each event."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_score import compare
from support import Evaluation, aligned


@dataclass(frozen=True)
class Event:
    evaluation: Evaluation
    words: Optional[tuple]

    def __post_init__(self):
        e = self.evaluation
        if e.censored:
            if self.words is not None or e.false_positives is not None or e.recovery:
                raise ValueError('censored event has an alarm record')
            return
        if (not e.recovery or tuple(sorted(set(e.recovery))) != e.recovery
                or type(self.words) is not tuple or len(self.words) != 2
                or any(type(w) is not str or len(w) != len(e.recovery)
                       or set(w) - {'0','1'} for w in self.words)
                or tuple(w.count('1') for w in self.words) != e.false_positives):
            raise ValueError('inconsistent paired alarms')


def event(source, schedule, keys, first, second, candidate, comparator,
          left, right, end, *, limits):
    """Run the existing review once. Materialize each key/value pair exactly once."""
    a, b = (tuple((key,value) for key,value in rows) for rows in (candidate,comparator))
    panel, result = compare(source,schedule,keys,first,second,a,b,left,right,end,limits=limits)
    if result.censored:
        return panel, Event(result,None)
    words = []
    for rows in (a,b):
        scores = aligned(keys,rows)
        words.append(''.join('1' if 2*scores[i] >= 1 else '0' for i in result.recovery))
    return panel, Event(result,tuple(words))


def tally(events):
    """Count a complete, externally defined event roster, retaining joint reason sets."""
    cells, reasons = Counter(), Counter()
    total = 0
    for item in events:
        if type(item) is not Event:
            raise ValueError('expected one result per roster slot')
        total += 1
        if item.words is None:
            reasons[item.evaluation.censored] += 1
        else:
            cells[(len(item.evaluation.recovery),*item.words)] += 1
    return total, cells, reasons
