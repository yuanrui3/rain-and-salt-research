"""Count distinguishable terminal scalar responses for an integer output table."""


def differences(values):
    if not values or any(type(v) is not int for v in values):
        raise ValueError('Expected a nonempty integer table')
    return tuple(b-a for a,b in zip(values,values[1:]))


def word_count(values):
    d = differences(values)
    n = len(d)
    return 1+sum((n-w+1)*len({d[j:j+w] for j in range(n-w+1)
                              if d[j] and d[j+w-1]}) for w in range(1,n+1))


def prefix_count(values):
    """Charge each effective word to its earliest occurrence."""
    n = len(values)-1
    same = [0]*(n+1)
    total = 1
    for i in range(n-1,-1,-1):
        prior = 0
        # same[j+1] still refers to the row for i+1.
        for j in range(i):
            equal = values[i+1]-values[i] == values[j+1]-values[j]
            same[j] = same[j+1]+1 if equal else 0
            prior = max(prior,same[j])
        if values[i+1]!=values[i]:
            for stop in range(i+prior+1,n+1):
                if values[stop]!=values[stop-1]:
                    total += n-(stop-i)+1
    return total
