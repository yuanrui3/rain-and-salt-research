"""Cross-check all sequences of three local statuses for windows through 12 s."""
from itertools import product
from resolution import possible
from witness import loss


def all_cases(end):
    # A word has one bit per sample after the two baseline times.
    # Group the complete binary words by their original categorical decision.
    n = end-1
    groups = {}
    ones = [0]*n
    for k in range(2**n):
        response = [0, 0]
        for i in range(n):
            present = (k >> i) & 1
            if present:
                ones[i] |= 1 << k
            response.append(10+present)
        answer = loss(response)
        groups[answer] = groups.get(answer, 0) | (1 << k)
    universe = (1 << 2**n)-1
    return groups, [(universe ^ v, v, universe) for v in ones], universe


def verify(end):
    groups, admissible, universe = all_cases(end)
    # At q=4 and zero miss, 0 is forced quiet, 16 forced resolved,
    # and 8 admits both. No trajectory or physical state model is used.
    examples = ((0, 0), (16, 0), (8, 0))
    count = 0
    for flags in product(range(3), repeat=end-1):
        words = universe
        for options, flag in zip(admissible, flags, strict=True):
            words &= options[flag]
        reference = {answer for answer, group in groups.items() if group & words}
        levels = ((0, 0), (0, 0))+tuple(examples[k] for k in flags)
        assert set(possible(levels, 4)) == reference
        count += 1
    return count


if __name__ == '__main__':
    total = sum(verify(end) for end in range(4, 13))
    assert total == (3**12-3**3)//2
    print('PASS', total, 'invented sequences of local statuses over nine window lengths')
