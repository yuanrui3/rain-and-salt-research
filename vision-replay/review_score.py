"""Pass a complete blinded review to the offline single-transition evaluator."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review_pair import inventory
from support import evaluate


def compare(source, schedule, keys, first, second, candidate, comparator,
            left, right, end, *, limits):
    """Keep review metadata in the evaluator. Both predictors have already run."""
    panel = inventory(source, keys, first, second)
    labels = tuple((k, assessment.glass) for k, assessment in panel)
    result = evaluate(schedule, keys, candidate, comparator, labels,
                      left, right, end, mode='interval', limits=limits)
    return panel, result
