"""Write raw streams in the declared order. No external data or dictionary."""
import zlib
from seek import compress, groups, inflate
from seek_source import sequences


def archive(series):
    yield f'zlib {zlib.ZLIB_VERSION} {zlib.ZLIB_RUNTIME_VERSION}'
    for key, entries in sorted(series.items()):
        originals = [x for x, _ in entries]
        for visits in (1, 3, 9):
            for block, chunk in enumerate(groups(originals, visits)):
                encoded = compress(chunk)
                assert inflate(encoded, len(chunk)) == chunk
                yield ' '.join((*key, str(visits), str(block), encoded.hex()))


if __name__ == '__main__':
    print('\n'.join(archive(sequences())))
