from table import HERE,tables


def main():
    text = (HERE/'Results.md').read_text()
    scores = (HERE/'scores.txt').read_text()
    bounds = (HERE.parent/'snow-angle'/'bounds.txt').read_text()
    for block in tables(scores,bounds):
        assert text.count(block)==1
    assert text.count('\n|')==sum(len(b.splitlines()) for b in tables(scores,bounds))
    print('PASS both compression tables and prior control bounds')


if __name__=='__main__':
    main()
