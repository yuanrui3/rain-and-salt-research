"""Synthetic table, ordering and validation checks."""
from test_circle_score import baseline,invented
from circle_score import evaluate
from circle_table import read,tables,MATERIALS


def reject(lines):
    try:
        read(lines)
    except AssertionError:
        return
    raise AssertionError('corrupt table input accepted')


def run():
    source = invented()
    lines = [line for m in MATERIALS for line in evaluate(m,source,baseline(m,source))]
    parsed = read(lines)
    assert len(lines)==97 and len(list(tables(parsed)))==30
    reject(lines[:-1])
    reject(lines+lines[:1])
    reject([r for r in lines if not r.startswith('primary ')])
    for i,new in ((0,'unknown'),(3,'12'),(4,'999'),(6,'-1'),(8,'400'),
                  (9,'nan'),(12,'1.5'),(15,'999'),(16,'-2.'),(17,'bad'),(18,'U'*221)):
        corrupt = lines.copy()
        tokens = corrupt[0].split()
        assert tokens[i]!=new
        tokens[i] = new
        corrupt[0] = ' '.join(tokens)
        reject(corrupt)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
    print('PASS 96 constructed cells and fourteen rejected edits')
