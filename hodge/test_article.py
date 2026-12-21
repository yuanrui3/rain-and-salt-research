"""Check the manuscript, the four numeric rows and every equal-budget decision."""
from report import HERE, D, parse, table


def verify(results, article, data):
    fractions, ratios = [], []
    for edge in ('out', 'in'):
        share, rows, _ = data[12, 'analytic', edge]
        fractions.append(f'{100*D(share):.2f}%')
        ratios.append(f"{rows['Limit'][0]/rows['Direct'][0]:.2f}")
    assert all(value in article for value in fractions)
    assert ' and '.join(ratios)+' times the slope RMS error' in article
    assert 'The ratios were '+' and '.join(ratios)+'.' in results
    assert all(results.count(row) == 1 for row in table(data))
    assert 'beat both direct and cosine coding on outgoing edges only.' in article
    assert 'direct 214-byte code' in article
    assert 'best height minimizes slope error alone' in results
    assert '7, 8 | Direct wins | Direct wins |' in results
    assert '| 10 | Split wins | Direct wins |' in results
    assert '| 12 | Split wins | Cosine wins for analytic and neural, Split for the table |' in results
    assert '| 13 | Split wins | Split wins |' in results
    for (t, material, edge), (share, rows, decisions) in data.items():
        if t in (2, 14, 16):
            assert share == 'NA' and decisions == ('tie',)*3
            continue
        assert decisions[0] == 'higher'
        if t == 7:
            assert data[8,material,edge] == (share, rows, decisions)
        scores = {label: rows[label][0] for label in ('Split','Direct','Cosine')}
        top = min(scores, key=scores.get)
        assert all(v > scores[top]+D('2e-12') for k, v in scores.items() if k != top)
        if t <= 8 or (t == 10 and edge == 'in'):
            assert top == 'Direct'
        elif t == 12 and edge == 'in' and material != 'table':
            assert top == 'Cosine'
        else:
            assert top == 'Split'


def run():
    root = HERE.parent
    path = root/'PAPER.md'
    text = (path if path.exists() else root/'Manuscript.md').read_text()
    paragraph, = [x for x in text.splitlines() if 'hodge/Results.md' in x]
    note = (HERE/'Results.md').read_text()
    data = parse((HERE/'scores.txt').read_text())
    verify(note, paragraph, data)
    for old in ('25.98%', '16.02%', '3.31', 'outgoing edges only', '214-byte',
                '1.1199', '7, 8 | Direct', '10 | Split', 'Cosine wins', '13 | Split'):
        try:
            verify(note.replace(old,'?'), paragraph.replace(old,'?'), data)
        except AssertionError:
            continue
        raise AssertionError(old)
    print('PASS 54 decisions, numeric tables and ten altered statements')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    run()
