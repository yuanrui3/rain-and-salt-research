"""Charge stream padding and the complete wrapped representation separately."""
from packet import pack,unpack,NAMES
from layout_check import serialize,compare


def charges(records,width):
    baseline = serialize(records,width)
    sizes = compare(records,width)
    assert tuple(sizes)==NAMES
    for name,size in sizes.items():
        if size is None:
            continue
        packet = pack(records,width,name)
        assert len(packet)==size+6
        restored = unpack(packet)
        assert restored==(records,width,name)
        assert pack(*restored)==packet and serialize(restored[0],width)==baseline
    return sizes


def report(n,width,sizes):
    raw = sizes['Raw']
    assert raw==(2*n-1)*(width//8)
    lines = [
        '# Lossless packing of the common-heat table','',
        f'The [comparison](Plan.md) keeps {n:,} records, {width}-bit integers and two bytes per liquid cell. The final upper endpoint is implicit.',
        '', '| Layout | Payload bytes | Wrapped bytes | Bytes saved | Payload reduction |',
        '| --- | --- | --- | --- | --- |']
    for name in NAMES:
        size = sizes[name]
        if size is None:
            lines.append(f'| {name} | Unordered | — | — | — |')
        else:
            savings = raw-size
            lines.append(f'| {name} | {size:,} | {size+6:,} | {savings:,} | {100*savings/raw:.3f}% |')
    lines += ['',
        'Raw stores the two original columns at full width. Columns encodes those columns separately. Interleaved alternates representatives and upper endpoints in record order. An unordered stream is ineligible. The six-byte wrapper carries the record count, integer width and layout tag. Byte savings are identical with or without this wrapper.',
        '', 'Each reported layout reproduced every original byte after decoding. This is a storage comparison. Expanding the payload at load time can restore the original memory cost. The experiment does not measure speed or visual quality.']
    return '\n'.join(lines)
