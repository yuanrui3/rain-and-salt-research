"""Primal and dual witnesses for one set of corrected angular readings."""
from math import prod


def optimize(x, y, unit):
    """Use an exact slack basis and Bland's pivot rule. Unit is a field element."""
    zero = unit-unit
    n = len(x)
    if n != len(y) or not n or any(not a<b for a,b in zip(x,x[1:])) or any(not zero<t for t in y):
        raise ValueError('strictly increasing nodes and positive readings required')
    matrix = [[prod((z-t for t in x[:k]), start=unit) for k in range(n)] for z in x]
    # Variables c0,...,c(n-1), s = 1 - tolerance, 2n nonnegative slacks.
    table = []
    for sign in [unit,-unit]:
        for row, v in zip(matrix,y):
            body = [sign*q for q in row]+[v]
            body.extend(unit if i==len(table) else zero for i in range(2*n))
            table.append(body + [(unit+sign)*v])
    obj = [zero]*n+[unit]+[zero]*(2*n+1)
    basis = list(range(n+1,3*n+1))
    visited = set()
    while True:
        ids = tuple(sorted(basis))
        assert ids not in visited
        visited.add(ids)
        col = next((j for j,t in enumerate(obj[:-1]) if zero<t),None)
        if col is None:
            break
        candidates = [(row[-1]/row[col],basis[i],i) for i,row in enumerate(table) if zero<row[col]]
        _,_,p = min(candidates)
        pivot = [v/table[p][col] for v in table[p]]
        def eliminate(row):
            if row[col] == zero:
                return row
            return [v-row[col]*t for v,t in zip(row,pivot)]
        obj = eliminate(obj)
        table = [pivot if i==p else eliminate(row) for i,row in enumerate(table)]
        basis[p] = col
        assert all(not row[-1]<zero for row in table)
    solution = [zero]*(3*n+1)
    for b,row in zip(basis,table):
        solution[b] = row[-1]
    assert solution[n] == -obj[-1]
    values = [sum((v*c for v,c in zip(row,solution[:n])),zero) for row in matrix]
    dual = [obj[n+1+i]-obj[2*n+1+i] for i in range(n)]
    return unit-solution[n], values, dual
