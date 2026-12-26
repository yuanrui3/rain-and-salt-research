"""Count with uncompressed responses for zero or one shared unit step."""


def raw_count(table,h):
    if h not in (0,1) or len(table)<2:
        raise ValueError('Expected at least two states and horizon zero or one')
    n = len(table)-1
    def state(i,d):
        return min(n,max(0,i+d))
    shifts = (0,) if h==0 else (-1,0,1)
    outputs = [tuple(table[state(i,d)] for d in shifts) for i in range(n+1)]
    probes = [tuple(table[min(n,state(i,d)+1)]-table[state(i,d)] for d in shifts)
              for i in range(n+1)]
    edges = tuple(tuple(y-x for x,y in zip(a,b)) for a,b in zip(outputs,outputs[1:]))
    active = [outputs[i]!=outputs[i+1] or probes[i]!=probes[i+1] for i in range(n)]
    total = len(set(probes))
    probes = tuple(probes)
    for k in range(1,n+1):
        blocks = set()
        for start in range(n-k+1):
            end = start+k
            if active[start] and active[end-1]:
                blocks.add((probes[start:end+1],edges[start:end]))
        total += (n-k+1)*len(blocks)
    return total
